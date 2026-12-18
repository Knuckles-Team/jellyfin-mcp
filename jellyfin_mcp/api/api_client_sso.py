# Single sign-on client over the stock session
from typing import Any

import requests
from scion_sdk.exceptions import RefusalError
from scion_sdk.mcp.destructive import destructive_operation

from jellyfin_mcp.api.api_client_base import ApiBase
from jellyfin_mcp.connector_contracts import composite


def _plugin_absent(exc: requests.HTTPError) -> RefusalError | None:
    """The typed refusal when the server answers 404 on a plugin route."""
    if getattr(getattr(exc, "response", None), "status_code", None) == 404:
        return RefusalError(
            "SSO_PLUGIN_ABSENT", "the single sign-on plugin is not installed"
        )
    return None


def _public_config(config: dict[str, Any]) -> dict[str, Any]:
    """One provider config with the client secret removed (CONN-JELLYFIN-MCP-R010)."""
    return {
        "endpoint": config.get("OidEndpoint"),
        "enabled": bool(config.get("Enabled", False)),
        "role_claim": config.get("RoleClaim"),
        "roles": [str(role) for role in config.get("Roles") or []],
        "admin_roles": [str(role) for role in config.get("AdminRoles") or []],
        "canonical_links": {
            str(name): str(user_id)
            for name, user_id in (config.get("CanonicalLinks") or {}).items()
        },
    }


class SsoClient:
    """The single sign-on plugin endpoints over the stock client's session.

    CONN-JELLYFIN-MCP-R010: the plugin answers on its own routes
    (``/sso/OID/...``), which the generated client does not serve. The client
    reuses the stock client's session, carries the provider's client secret
    through the write path and never returns it: every write reads the
    provider config, changes only the link map and writes the whole config
    back, so no other field changes.
    """

    def __init__(self, stock: ApiBase) -> None:
        self._stock = stock

    def _configs(self) -> dict[str, Any]:
        """The provider configs as the plugin holds them, secret included."""
        try:
            configs = self._stock.request("GET", "/sso/OID/Get")
        except requests.HTTPError as exc:
            refusal = _plugin_absent(exc)
            if refusal is not None:
                raise refusal from exc
            raise
        return configs if isinstance(configs, dict) else {}

    def _user_known(self, user_id: str) -> bool:
        """True when the stock user endpoint holds the id."""
        try:
            self._stock.request("GET", f"/Users/{user_id}")
        except requests.HTTPError as exc:
            if getattr(getattr(exc, "response", None), "status_code", None) == 404:
                return False
            raise
        return True

    def get_sso_providers(self) -> dict[str, Any]:
        """GET /sso/OID/Get — the providers, each with the client secret removed."""
        return {
            provider: _public_config(config)
            for provider, config in sorted(self._configs().items())
        }

    # Row: CONN-JELLYFIN-MCP-R010 — declared destructive: the effect is the
    # owner-approval gate until scion-sdk 0.18.1 replaces it with
    # approval_required.
    @destructive_operation
    def add_sso_provider_config(self, provider: str, body: dict[str, Any]) -> Any:
        """POST /sso/OID/Add/{provider} — writes one provider config back whole."""
        try:
            return self._stock.request(
                "POST", f"/sso/OID/Add/{provider}", json_data=body
            )
        except requests.HTTPError as exc:
            refusal = _plugin_absent(exc)
            if refusal is not None:
                raise refusal from exc
            raise

    @composite
    def sso_list_providers(self) -> dict[str, Any]:
        """GET /sso/OID/Get — read the single sign-on providers.

        Each provider is returned with the client secret removed.
        """
        providers = self.get_sso_providers()
        return {
            "providers": [
                {"provider": provider, **public}
                for provider, public in providers.items()
            ],
            "count": len(providers),
        }

    @composite
    # Row: CONN-JELLYFIN-MCP-R010 — declared destructive: the effect is the
    # owner-approval gate until scion-sdk 0.18.1 replaces it with
    # approval_required.
    @destructive_operation
    def sso_link_user(
        self, provider: str, external_username: str, user_id: str
    ) -> dict[str, Any]:
        """Add one canonical link from an external username to one local user.

        Idempotent: a link that already points at the user changes nothing, and
        a link that points at another user refuses rather than reassigning. The
        write reads the provider config, changes only the link map and writes
        the whole config back, so no other field changes and the client secret
        is carried through without being returned. The audit record carries the
        provider name and the two ids only.
        """
        provider = provider.strip()
        external_username = external_username.strip()
        user_id = str(user_id).strip()
        providers = self.get_sso_providers()
        if provider not in providers:
            raise RefusalError(
                "SSO_PROVIDER_UNKNOWN",
                f"the server holds no provider named {provider}",
            )
        held = providers[provider]["canonical_links"].get(external_username)
        if held is not None and held != user_id:
            raise RefusalError(
                "SSO_LINK_CONFLICT",
                f"the external name {external_username} is linked to another user",
            )
        if not self._user_known(user_id):
            raise RefusalError(
                "USER_UNKNOWN", f"the server holds no user with id {user_id}"
            )
        changed = held != user_id
        if changed:
            config = self._configs()[provider]
            links = {
                str(name): value
                for name, value in (config.get("CanonicalLinks") or {}).items()
            }
            links[external_username] = user_id
            body = dict(config)
            body["CanonicalLinks"] = links
            self.add_sso_provider_config(provider, body)
        return {
            "provider": provider,
            "external_username": external_username,
            "user_id": user_id,
            "changed": changed,
            "message": (
                "the link now holds"
                if changed
                else "the link already held; nothing changed"
            ),
        }

    @composite
    # Row: CONN-JELLYFIN-MCP-R010 — declared destructive: the effect is the
    # owner-approval gate until scion-sdk 0.18.1 replaces it with
    # approval_required.
    @destructive_operation
    def sso_unlink_user(
        self, provider: str, external_username: str, user_id: str
    ) -> dict[str, Any]:
        """Remove one canonical link from an external username, idempotently.

        A link that is already absent changes nothing; a link that points at
        another user refuses rather than removing it. The write reads the
        provider config, changes only the link map and writes the whole config
        back, so no other field changes and the client secret is carried
        through without being returned.
        """
        provider = provider.strip()
        external_username = external_username.strip()
        user_id = str(user_id).strip()
        providers = self.get_sso_providers()
        if provider not in providers:
            raise RefusalError(
                "SSO_PROVIDER_UNKNOWN",
                f"the server holds no provider named {provider}",
            )
        held = providers[provider]["canonical_links"].get(external_username)
        if held is not None and held != user_id:
            raise RefusalError(
                "SSO_LINK_CONFLICT",
                f"the external name {external_username} is linked to another user",
            )
        if held is None:
            return {
                "provider": provider,
                "external_username": external_username,
                "user_id": user_id,
                "changed": False,
                "message": "the link was already absent; nothing changed",
            }
        if not self._user_known(user_id):
            raise RefusalError(
                "USER_UNKNOWN", f"the server holds no user with id {user_id}"
            )
        config = self._configs()[provider]
        links = {
            str(name): value
            for name, value in (config.get("CanonicalLinks") or {}).items()
        }
        links.pop(external_username, None)
        body = dict(config)
        body["CanonicalLinks"] = links
        self.add_sso_provider_config(provider, body)
        return {
            "provider": provider,
            "external_username": external_username,
            "user_id": user_id,
            "changed": True,
            "message": "the link is removed",
        }

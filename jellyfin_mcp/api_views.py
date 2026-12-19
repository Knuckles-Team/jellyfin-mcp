# Closed, allowlisted response views for the credential-capable reads.
#
# Coordinator rule (lane oc-uc-jellyfin-fix): a tool that returns
# configuration capable of holding credentials returns a NAMED response
# model with an ALLOWLIST of fields — built by picking those fields from
# the upstream dict, never by dropping some — so a new upstream field
# cannot leak through a denylist helper.
#
# The kept fields' wire values are the upstream values unchanged; the
# model field names are this connector's snake_case contract.
from typing import Any

from pydantic import BaseModel, Field

# --- Single sign-on provider reads (CONN-JELLYFIN-MCP-R010) -------------


class SsoProviderView(BaseModel):
    """One provider config with the client secret removed (allowlist)."""

    endpoint: str | None = None
    enabled: bool = False
    role_claim: str | None = None
    roles: list[str] = Field(default_factory=list)
    admin_roles: list[str] = Field(default_factory=list)
    canonical_links: dict[str, str] = Field(default_factory=dict)


class SsoProviderRow(SsoProviderView):
    """One provider in the listing: the provider name plus the view fields."""

    provider: str


class SsoProvidersView(BaseModel):
    """The providers, keyed by provider name."""

    providers: dict[str, SsoProviderView] = Field(default_factory=dict)


class SsoProviderListView(BaseModel):
    """The providers as a list with its count."""

    providers: list[SsoProviderRow] = Field(default_factory=list)
    count: int = 0


def build_sso_provider_view(config: dict[str, Any]) -> SsoProviderView:
    """One upstream provider config, picked by allowlist."""
    return SsoProviderView(
        endpoint=config.get("OidEndpoint"),
        enabled=bool(config.get("Enabled", False)),
        role_claim=config.get("RoleClaim"),
        roles=[str(role) for role in config.get("Roles") or []],
        admin_roles=[str(role) for role in config.get("AdminRoles") or []],
        canonical_links={
            str(name): str(user_id)
            for name, user_id in (config.get("CanonicalLinks") or {}).items()
        },
    )


def build_sso_providers_view(configs: dict[str, Any]) -> SsoProvidersView:
    """The upstream provider configs, each picked by allowlist."""
    return SsoProvidersView(
        providers={
            provider: build_sso_provider_view(config)
            for provider, config in sorted(configs.items())
            if isinstance(config, dict)
        }
    )


def build_sso_provider_list_view(configs: dict[str, Any]) -> SsoProviderListView:
    """The listing shape: every provider row with its name, plus the count."""
    views = build_sso_providers_view(configs).providers
    return SsoProviderListView(
        providers=[
            SsoProviderRow(provider=provider, **view.model_dump())
            for provider, view in views.items()
        ],
        count=len(views),
    )

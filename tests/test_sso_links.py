"""CONN-JELLYFIN-MCP-R010: single sign-on links are idempotent and secret-free."""

import asyncio
from unittest.mock import MagicMock

import pytest
import requests
from scion_sdk.exceptions import RefusalError

from jellyfin_mcp.api.api_client_sso import SsoClient

ENDPOINT = "https://id.example.test/realms/master"


class RecordedJellyfin:
    """The server as a recorded fixture: the plugin state behind one request method."""

    def __init__(self):
        self.plugin_present = True
        self.writes: list[tuple[str, str, dict | None]] = []
        # The provider's OIDC client secret is a synthetic fixture value
        # (example vocabulary), never a credential.
        self.providers = {
            "Authentik": {
                "OidEndpoint": ENDPOINT,
                "OidClientId": "jellyfin-client",
                "OidSecret": "example-oid-fixture",
                "Enabled": True,
                "EnableAuthorization": True,
                "EnableAllFolders": False,
                "EnabledFolders": [],
                "Roles": ["jellyfin"],
                "AdminRoles": ["admin"],
                "RoleClaim": "roles",
                "CanonicalLinks": {"person-one": "user-1"},
            }
        }
        self.users = {"user-1": "person-one", "user-2": "person-two"}

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None,
        json_data: dict | None = None,
    ):
        if not self.plugin_present and endpoint.startswith("/sso/"):
            raise requests.HTTPError(
                "404 Not Found", response=MagicMock(status_code=404)
            )
        if method == "GET" and endpoint == "/sso/OID/Get":
            return {
                name: dict(config, CanonicalLinks=dict(config["CanonicalLinks"]))
                for name, config in self.providers.items()
            }
        if method == "GET" and endpoint.startswith("/Users/"):
            user_id = endpoint[len("/Users/") :]
            if user_id in self.users:
                return {"Id": user_id, "Name": self.users[user_id]}
            raise requests.HTTPError(
                "404 Not Found", response=MagicMock(status_code=404)
            )
        if method == "POST" and endpoint.startswith("/sso/OID/Add/"):
            provider = endpoint[len("/sso/OID/Add/") :]
            self.providers[provider] = dict(json_data)
            self.writes.append((method, endpoint, json_data))
            return None
        raise AssertionError(f"unexpected request: {method} {endpoint}")


@pytest.mark.spec("CONN-JELLYFIN-MCP-R010")
# spec: CONN-JELLYFIN-MCP-R010
def test_links_are_idempotent_and_the_secret_never_leaves() -> None:
    """The read-back shows each link change and the secret never appears.

    The confirmation gate holds every link write until the call confirms, a
    repeat call changes nothing, and each typed refusal of the row fires.
    """
    from fastmcp import Client, FastMCP
    from scion_sdk.mcp.method_tools import register_method_tools

    import jellyfin_mcp.closed_reads as closed_reads

    server = RecordedJellyfin()
    sso = SsoClient(server)
    mcp = FastMCP("jellyfin-under-test")
    register_method_tools(mcp, SsoClient, lambda: sso, prefix="jellyfin")
    # The closed SSO reads are hand-served; their client dependency is the
    # recorded server for this test.
    recorded = closed_reads.get_sso_client
    closed_reads.get_sso_client = lambda: sso
    try:
        closed_reads.register_closed_read_views(mcp)
    finally:
        closed_reads.get_sso_client = recorded

    async def call(tool: str, arguments: dict):
        async with Client(mcp) as client:
            return (await client.call_tool(tool, arguments)).structured_content

    # The read lists every provider with the client secret removed.
    listing = asyncio.run(call("jellyfin_sso_list_providers", {}))
    assert listing["count"] == 1
    provider = listing["providers"][0]
    assert provider["provider"] == "Authentik"
    assert provider["endpoint"] == ENDPOINT
    assert provider["enabled"] is True
    assert provider["role_claim"] == "roles"
    assert provider["roles"] == ["jellyfin"]
    assert provider["admin_roles"] == ["admin"]
    assert provider["canonical_links"] == {"person-one": "user-1"}
    assert "example-oid-fixture" not in str(listing)

    # An unapproved call changes nothing: the gate holds the write.
    unconfirmed = asyncio.run(
        call(
            "jellyfin_sso_link_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
            },
        )
    )
    assert server.writes == []
    assert unconfirmed["cancelled"] is True

    # Confirmed: the link is added and the read-back shows it.
    linked = asyncio.run(
        call(
            "jellyfin_sso_link_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
                "confirm": True,
            },
        )
    )
    assert linked["changed"] is True
    assert server.providers["Authentik"]["CanonicalLinks"]["person-two"] == "user-2"
    shown = asyncio.run(call("jellyfin_sso_list_providers", {}))
    assert shown["providers"][0]["canonical_links"]["person-two"] == "user-2"
    # The write changed only the link map: the secret rode through, the rest held.
    assert server.providers["Authentik"]["OidSecret"] == "example-oid-fixture"
    assert server.providers["Authentik"]["OidEndpoint"] == ENDPOINT
    assert server.providers["Authentik"]["Roles"] == ["jellyfin"]
    assert len(server.writes) == 1
    # The audit record carries the provider name and the two ids only.
    assert set(linked) == {
        "provider",
        "external_username",
        "user_id",
        "changed",
        "message",
    }
    assert "example-oid-fixture" not in str(linked)

    # A repeat call with the same arguments changes nothing and says so.
    repeat = asyncio.run(
        call(
            "jellyfin_sso_link_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
                "confirm": True,
            },
        )
    )
    assert repeat["changed"] is False
    assert len(server.writes) == 1
    assert "nothing changed" in repeat["message"]

    # An unapproved unlink changes nothing either.
    gated = asyncio.run(
        call(
            "jellyfin_sso_unlink_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
            },
        )
    )
    assert gated["cancelled"] is True
    assert len(server.writes) == 1

    # Confirmed: the link is removed and the read-back shows it gone.
    unlinked = asyncio.run(
        call(
            "jellyfin_sso_unlink_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
                "confirm": True,
            },
        )
    )
    assert unlinked["changed"] is True
    assert "person-two" not in server.providers["Authentik"]["CanonicalLinks"]
    gone = asyncio.run(call("jellyfin_sso_list_providers", {}))
    assert "person-two" not in str(gone)
    assert server.providers["Authentik"]["OidSecret"] == "example-oid-fixture"
    assert len(server.writes) == 2

    # A repeat unlink changes nothing.
    again = asyncio.run(
        call(
            "jellyfin_sso_unlink_user",
            {
                "provider": "Authentik",
                "external_username": "person-two",
                "user_id": "user-2",
                "confirm": True,
            },
        )
    )
    assert again["changed"] is False
    assert len(server.writes) == 2

    # The typed refusals of the row.
    absent = RecordedJellyfin()
    absent.plugin_present = False
    with pytest.raises(RefusalError) as plugin:
        SsoClient(absent)._sso_list_providers()
    assert plugin.value.reason == "SSO_PLUGIN_ABSENT"

    with pytest.raises(RefusalError) as unknown_provider:
        sso.sso_link_user("Okta", "person-three", "user-2")
    assert unknown_provider.value.reason == "SSO_PROVIDER_UNKNOWN"

    with pytest.raises(RefusalError) as conflict:
        sso.sso_link_user("Authentik", "person-one", "user-2")
    assert conflict.value.reason == "SSO_LINK_CONFLICT"

    with pytest.raises(RefusalError) as unknown_user:
        sso.sso_link_user("Authentik", "person-four", "user-ghost")
    assert unknown_user.value.reason == "USER_UNKNOWN"

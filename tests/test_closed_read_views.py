"""The credential-capable reads serve closed, allowlisted views."""

import asyncio

import pytest

from jellyfin_mcp.api_views import (
    SsoProviderListView,
    SsoProviderRow,
    SsoProvidersView,
    SsoProviderView,
    build_sso_provider_list_view,
    build_sso_provider_view,
)

ENDPOINT = "https://id.example.test/realms/master"

#: The upstream fields an allowlist must drop and a denylist would leak:
#: synthetic fixture values in example vocabulary, never credentials.
EXTRA_FIELDS = {
    "client_secret_new": "example-extra-fixture",
    "api_key": "example-api-fixture",
    "extra": "example-extra-value",
}

FORBIDDEN_FIELD_WORDS = ("secret", "token", "password", "key")


def _provider_fixture() -> dict:
    """One upstream provider config: the row's fields plus the extras."""
    config = {
        "OidEndpoint": ENDPOINT,
        "OidClientId": "jellyfin-client",
        "OidSecret": "example-oid-fixture",
        "Enabled": True,
        "EnableAuthorization": True,
        "Roles": ["jellyfin"],
        "AdminRoles": ["admin"],
        "RoleClaim": "roles",
        "CanonicalLinks": {"person-one": "user-1"},
    }
    config.update(EXTRA_FIELDS)
    return config


@pytest.mark.spec("CONN-JELLYFIN-MCP-R010")
# spec: CONN-JELLYFIN-MCP-R010
def test_sso_views_are_closed_allowlists() -> None:
    """The SSO read views carry exactly the row's fields and nothing else.

    The exact field set of each model, no field name holding a credential
    word, and an unknown extra upstream field never appears in the output;
    the kept fields' values are the upstream values unchanged.
    """
    assert set(SsoProviderView.model_fields) == {
        "endpoint",
        "enabled",
        "role_claim",
        "roles",
        "admin_roles",
        "canonical_links",
    }
    assert set(SsoProviderRow.model_fields) == {
        "provider",
        "endpoint",
        "enabled",
        "role_claim",
        "roles",
        "admin_roles",
        "canonical_links",
    }
    assert set(SsoProvidersView.model_fields) == {"providers"}
    assert set(SsoProviderListView.model_fields) == {"providers", "count"}
    models = (SsoProviderView, SsoProviderRow, SsoProvidersView, SsoProviderListView)
    for model in models:
        for name in model.model_fields:
            assert not any(word in name.casefold() for word in FORBIDDEN_FIELD_WORDS)
    dumped = build_sso_provider_view(_provider_fixture()).model_dump()
    assert not {"client_secret_new", "api_key", "extra"} & set(dumped)
    assert dumped["endpoint"] == ENDPOINT
    assert dumped["enabled"] is True
    assert dumped["role_claim"] == "roles"
    assert dumped["roles"] == ["jellyfin"]
    assert dumped["admin_roles"] == ["admin"]
    assert dumped["canonical_links"] == {"person-one": "user-1"}
    assert "example-oid-fixture" not in str(dumped)
    listing = build_sso_provider_list_view({"Authentik": _provider_fixture()})
    assert listing.model_dump()["count"] == 1
    row = listing.model_dump()["providers"][0]
    assert row["provider"] == "Authentik"
    assert row["endpoint"] == ENDPOINT
    assert "example-oid-fixture" not in str(listing.model_dump())


@pytest.mark.spec("CONN-JELLYFIN-MCP-R010")
# spec: CONN-JELLYFIN-MCP-R010
def test_sso_reads_serve_closed_named_views() -> None:
    """The served SSO reads expose closed named output schemas.

    Each served SSO read carries the model's properties in its output
    schema, never an open additionalProperties, and is served read-only.
    """
    from scion_sdk.connector import build_server

    _, mcp = build_server(
        "jellyfin_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def collect():
        return {tool.name: tool for tool in await mcp.list_tools()}

    served = asyncio.run(collect())
    for tool in ("jellyfin_get_sso_providers", "jellyfin_sso_list_providers"):
        annotations = served[tool].annotations
        assert annotations.read_only_hint is True
        schema = served[tool].output_schema
        assert schema and schema.get("properties")
        assert schema.get("additionalProperties") is not True

"""The credential-capable reads: closed fixed-field views or destructive real content.

Row CONN-JELLYFIN-MCP-R013: a read whose content is free-form or can hold
credentials is served destructive with the real upstream content; a read
whose content is fixed and known is served read-only with a closed
allowlist view of its real fixed non-secret fields. No hollow receipt.
"""

import asyncio
import json
import secrets
from unittest.mock import patch

import pytest

from jellyfin_mcp.api_client import Api
from jellyfin_mcp.api_views import (
    AuthProviderListView,
    AuthProviderView,
    DefaultListingProviderView,
    RemoteImageProviderListView,
    RemoteImageProviderView,
    SsoProviderListView,
    SsoProviderRow,
    SsoProvidersView,
    SsoProviderView,
    StartupConfigurationView,
    SystemConfigurationView,
    build_auth_provider_list_view,
    build_default_listing_provider_view,
    build_remote_image_provider_list_view,
    build_sso_provider_list_view,
    build_sso_provider_view,
    build_startup_configuration_view,
    build_system_configuration_view,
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


class RecordedJellyfin(Api):
    """The Jellyfin server as a recorded fixture: content behind request()."""

    def __init__(self, payloads: dict):
        self.payloads = payloads
        self.calls: list[tuple[str, str]] = []

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None,
        json_data: dict | None = None,
    ):
        self.calls.append((method, endpoint))
        return self.payloads[endpoint]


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


#: The config reads whose served shape is a closed allowlist view: their
#: content is fixed and known, so they stay read-only (CONN-JELLYFIN-MCP-R013).
CLOSED_READS = (
    "jellyfin_get_configuration",
    "jellyfin_get_startup_configuration",
    "jellyfin_get_auth_providers",
    "jellyfin_get_remote_image_providers",
    "jellyfin_get_default_listing_provider",
)

#: The config reads whose content is free-form or can hold credentials:
#: served destructive with the real upstream content (CONN-JELLYFIN-MCP-R013).
DESTRUCTIVE_CONFIG_READS = (
    "jellyfin_get_named_configuration",
    "jellyfin_get_dashboard_configuration_page",
    "jellyfin_get_configuration_pages",
    "jellyfin_get_plugin_configuration",
    "jellyfin_tmdb_client_configuration",
)

CONFIG_MODELS = (
    SystemConfigurationView,
    StartupConfigurationView,
    AuthProviderView,
    AuthProviderListView,
    RemoteImageProviderView,
    RemoteImageProviderListView,
    DefaultListingProviderView,
)


@pytest.mark.spec("CONN-JELLYFIN-MCP-R003")
# spec: CONN-JELLYFIN-MCP-R003
def test_config_views_are_closed_allowlists() -> None:
    """The config read views carry exact allowlist field sets and nothing else.

    The exact field set of each model, no field name holding a credential
    word, and an unknown extra upstream field never appears in the output;
    the kept fields' values are the upstream values unchanged.
    """
    assert set(SystemConfigurationView.model_fields) == {
        "server_name",
        "ui_culture",
        "preferred_metadata_language",
        "metadata_country_code",
        "is_startup_wizard_completed",
        "cache_size",
        "library_monitor_delay",
        "remote_client_bitrate_limit",
    }
    assert set(StartupConfigurationView.model_fields) == {
        "server_name",
        "ui_culture",
        "metadata_country_code",
        "preferred_metadata_language",
    }
    assert set(AuthProviderView.model_fields) == {"name", "id"}
    assert set(AuthProviderListView.model_fields) == {"providers"}
    assert set(RemoteImageProviderView.model_fields) == {"name", "supported_images"}
    assert set(RemoteImageProviderListView.model_fields) == {"providers"}
    assert set(DefaultListingProviderView.model_fields) == {
        "provider_type",
        "country",
        "preferred_language",
        "enable_all_tuners",
    }
    for model in CONFIG_MODELS:
        for name in model.model_fields:
            assert not any(word in name.casefold() for word in FORBIDDEN_FIELD_WORDS)
    # An unknown extra upstream field never appears in the output, and the
    # kept fields' wire values are the upstream values unchanged.
    raw = {
        "ServerName": "example-server",
        "UICulture": "en-US",
        "PreferredMetadataLanguage": "en-US",
        "MetadataCountryCode": "US",
        "IsStartupWizardCompleted": True,
        "CacheSize": 1024,
        "LibraryMonitorDelay": 20,
        "RemoteClientBitrateLimit": 0,
        "client_secret_new": "example-extra-fixture",
        "api_key": "example-api-fixture",
        "extra": "example-extra-value",
    }
    system = build_system_configuration_view(raw).model_dump()
    assert set(system) == set(SystemConfigurationView.model_fields)
    assert system["server_name"] == "example-server"
    assert system["cache_size"] == 1024
    assert build_startup_configuration_view(raw).model_dump()["server_name"] == (
        "example-server"
    )
    listing = build_default_listing_provider_view(
        {
            "Type": "example-type",
            "Country": "example-country",
            "PreferredLanguage": "example-language",
            "EnableAllTuners": True,
            "Username": "example-user-fixture",
            "Password": "example-password-fixture",
            "api_key": "example-api-fixture",
        }
    ).model_dump()
    assert set(listing) == set(DefaultListingProviderView.model_fields)
    assert listing["provider_type"] == "example-type"
    images = build_remote_image_provider_list_view(
        [
            {
                "Name": "example-provider",
                "SupportedImages": ["Primary"],
                "api_key": "example-api-fixture",
            }
        ]
    ).model_dump()
    assert images["providers"][0]["name"] == "example-provider"
    assert images["providers"][0]["supported_images"] == ["Primary"]
    assert "api_key" not in str(images)
    auth = build_auth_provider_list_view(
        [
            "example-provider",
            {"Name": "example-object", "Id": "example-id", "api_key": "example-api-fixture"},
        ]
    ).model_dump()
    # The endpoint serves fixed NameIdPair rows: the view picks the rows'
    # real fixed non-secret fields, and a free-form extra can never enter.
    assert auth["providers"] == [
        {"name": "example-provider", "id": None},
        {"name": "example-object", "id": "example-id"},
    ]
    assert "api_key" not in str(auth)


@pytest.mark.spec("CONN-JELLYFIN-MCP-R003")
# spec: CONN-JELLYFIN-MCP-R003
def test_config_reads_serve_closed_named_views() -> None:
    """The served config reads carry their declared effect and shape.

    Each closed read is served read-only and carries the model's properties
    in its output schema, never an open additionalProperties; each
    credential-capable free-form read is served destructive (its real
    content rides behind the owner-approval gate, CONN-JELLYFIN-MCP-R013);
    the password-reset read is served destructive, as its tool name's write
    token forces.
    """
    from scion_sdk.connector import build_server

    _, mcp = build_server(
        "jellyfin_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def collect():
        return {tool.name: tool for tool in await mcp.list_tools()}

    served = asyncio.run(collect())
    for tool in CLOSED_READS:
        annotations = served[tool].annotations
        assert annotations.read_only_hint is True
        schema = served[tool].output_schema
        assert schema and schema.get("properties")
        assert schema.get("additionalProperties") is not True
    for tool in DESTRUCTIVE_CONFIG_READS:
        annotations = served[tool].annotations
        assert annotations.destructive_hint is True
        assert annotations.read_only_hint is False
    reset = served["jellyfin_get_password_reset_providers"].annotations
    assert reset.destructive_hint is True


@pytest.mark.spec("CONN-JELLYFIN-MCP-R013")
# spec: CONN-JELLYFIN-MCP-R013
def test_destructive_config_reads_return_the_real_upstream_content() -> None:
    """Each destructive config read returns the real upstream content whole.

    A recorded server answers each destructive read with a nested payload
    whose secret-named field holds a value minted at run time; the served
    tool output carries that content unchanged. A hollow receipt — an id,
    a name, an echo of the filter — would fail this test, because it drops
    the content the read exists to serve.
    """
    from fastmcp import Client, FastMCP

    from jellyfin_mcp.closed_reads import register_closed_read_views

    # The secret-named field's value is minted at run time, never a fixture
    # constant: only content the server actually answered can carry it.
    minted = secrets.token_hex(16)
    payloads = {
        "/System/Configuration/Display": {
            "DisplayPreferences": {"RestUrl": "https://api.example.test", "Theme": "dark"},
            "ApiKeys": {"External": minted},
        },
        "/web/ConfigurationPage": {
            "Name": "tv",
            "Html": "<div>example</div>",
            "SharedSecret": minted,
            "Tabs": [{"Name": "live", "ApiKey": minted}],
        },
        "/web/ConfigurationPages": [
            {"Name": "tv", "LinkedServices": {"ClientId": "example-client", "ClientSecret": minted}},
            {"Name": "dvr", "RecordingPath": "/example"},
        ],
        "/Plugins/example-plugin/Configuration": {
            "PluginId": "example-plugin",
            "ApiKey": minted,
            "Pages": [{"Name": "general", "ApiToken": minted}],
        },
        "/Tmdb/ClientConfiguration": {
            "TmdbApiKey": minted,
            "Countries": ["US"],
            "ImageOptions": {"CountryCode": "US"},
        },
    }

    server = RecordedJellyfin(payloads)
    mcp = FastMCP("jellyfin-hollow-under-test")
    # The destructive reads are hand-served; their client dependency is the
    # recorded server for this test.
    with patch("jellyfin_mcp.closed_reads.get_client", lambda: server):
        register_closed_read_views(mcp)

    async def call(tool: str, arguments: dict):
        async with Client(mcp) as client:
            result = await client.call_tool(tool, arguments)
        assert not result.is_error, f"{tool} errored instead of serving content"
        # The wire content is the tool output: a top-level list rides the
        # text content (fastmcp serves structured content for object shapes
        # only), and the text carries the real upstream payload as JSON.
        return json.loads(result.content[0].text)

    expected = [
        ("jellyfin_get_named_configuration", {"key": "Display"}, "/System/Configuration/Display"),
        ("jellyfin_get_dashboard_configuration_page", {"name": "tv"}, "/web/ConfigurationPage"),
        ("jellyfin_get_configuration_pages", {"enable_in_main_menu": True}, "/web/ConfigurationPages"),
        ("jellyfin_get_plugin_configuration", {"plugin_id": "example-plugin"}, "/Plugins/example-plugin/Configuration"),
        ("jellyfin_tmdb_client_configuration", {}, "/Tmdb/ClientConfiguration"),
    ]
    for tool, arguments, endpoint in expected:
        result = asyncio.run(call(tool, arguments))
        # The whole upstream payload reaches the caller, field for field.
        assert result == payloads[endpoint], f"{tool} did not return the real content"
        assert minted in json.dumps(result), f"{tool} dropped the run-time-minted value"
    # Every read went out as its real GET, once each.
    assert sorted(server.calls) == sorted(
        ("GET", endpoint) for endpoint in payloads
    )

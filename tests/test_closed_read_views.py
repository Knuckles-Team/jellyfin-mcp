"""The credential-capable reads serve closed, allowlisted views."""

import asyncio

import pytest

from jellyfin_mcp.api_views import (
    AuthProviderListView,
    ConfigurationPagesView,
    DashboardConfigurationPageView,
    DefaultListingProviderView,
    NamedConfigurationView,
    PluginConfigurationView,
    RemoteImageProviderListView,
    RemoteImageProviderView,
    SsoProviderListView,
    SsoProviderRow,
    SsoProvidersView,
    SsoProviderView,
    StartupConfigurationView,
    SystemConfigurationView,
    TmdbClientConfigurationView,
    build_auth_provider_list_view,
    build_configuration_pages_view,
    build_dashboard_configuration_page_view,
    build_default_listing_provider_view,
    build_named_configuration_view,
    build_plugin_configuration_view,
    build_remote_image_provider_list_view,
    build_sso_provider_list_view,
    build_sso_provider_view,
    build_startup_configuration_view,
    build_system_configuration_view,
    build_tmdb_client_configuration_view,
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


#: The config reads whose served shape is a closed allowlist view.
CONFIG_READS = (
    "jellyfin_get_configuration",
    "jellyfin_get_named_configuration",
    "jellyfin_get_dashboard_configuration_page",
    "jellyfin_get_configuration_pages",
    "jellyfin_get_plugin_configuration",
    "jellyfin_get_startup_configuration",
    "jellyfin_tmdb_client_configuration",
    "jellyfin_get_auth_providers",
    "jellyfin_get_remote_image_providers",
    "jellyfin_get_default_listing_provider",
)

CONFIG_MODELS = (
    SystemConfigurationView,
    StartupConfigurationView,
    NamedConfigurationView,
    DashboardConfigurationPageView,
    ConfigurationPagesView,
    PluginConfigurationView,
    TmdbClientConfigurationView,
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
    assert set(NamedConfigurationView.model_fields) == {"section_name"}
    assert set(DashboardConfigurationPageView.model_fields) == {"page_name"}
    assert set(ConfigurationPagesView.model_fields) == {"main_menu_only"}
    assert set(PluginConfigurationView.model_fields) == {"plugin_id"}
    assert set(TmdbClientConfigurationView.model_fields) == {"provider_name"}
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
            {"Name": "example-object", "api_key": "example-api-fixture"},
        ]
    ).model_dump()
    assert auth["providers"] == ["example-provider"]
    # The receipt views serve the read's identity only, never content.
    assert build_named_configuration_view(
        {"example-section": "x"}, "Display"
    ).model_dump() == {"section_name": "Display"}
    assert build_dashboard_configuration_page_view(
        {"html": "x"}, "tv"
    ).model_dump() == {"page_name": "tv"}
    assert build_configuration_pages_view({"pages": ["x"]}, None).model_dump() == {
        "main_menu_only": False
    }
    assert build_plugin_configuration_view(
        {"api_key": "x"}, "example-plugin"
    ).model_dump() == {"plugin_id": "example-plugin"}
    assert build_tmdb_client_configuration_view({"api_key": "x"}).model_dump() == {
        "provider_name": "tmdb"
    }


@pytest.mark.spec("CONN-JELLYFIN-MCP-R003")
# spec: CONN-JELLYFIN-MCP-R003
def test_config_reads_serve_closed_named_views() -> None:
    """The served config reads expose closed named output schemas.

    Each served config read carries the model's properties in its output
    schema, never an open additionalProperties, and is served read-only;
    the password-reset read is served destructive, as its tool name's
    write token forces.
    """
    from scion_sdk.connector import build_server

    _, mcp = build_server(
        "jellyfin_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def collect():
        return {tool.name: tool for tool in await mcp.list_tools()}

    served = asyncio.run(collect())
    for tool in CONFIG_READS:
        annotations = served[tool].annotations
        assert annotations.read_only_hint is True
        schema = served[tool].output_schema
        assert schema and schema.get("properties")
        assert schema.get("additionalProperties") is not True
    reset = served["jellyfin_get_password_reset_providers"].annotations
    assert reset.destructive_hint is True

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


# --- System configuration reads -----------------------------------------


class SystemConfigurationView(BaseModel):
    """The application configuration, allowlisted to safe scalar facts.

    The endpoint serves the whole server configuration, which holds
    credential-shaped settings; the allowlist keeps only the safe scalar
    facts a caller needs, picked from the upstream dict.
    """

    server_name: str | None = None
    ui_culture: str | None = None
    preferred_metadata_language: str | None = None
    metadata_country_code: str | None = None
    is_startup_wizard_completed: bool | None = None
    cache_size: int | None = None
    library_monitor_delay: int | None = None
    remote_client_bitrate_limit: int | None = None


class StartupConfigurationView(BaseModel):
    """The startup wizard configuration: the four fields it holds."""

    server_name: str | None = None
    ui_culture: str | None = None
    metadata_country_code: str | None = None
    preferred_metadata_language: str | None = None


class NamedConfigurationView(BaseModel):
    """The requested configuration section by name.

    The section content is server- and section-defined and can hold
    credentials, so the allowlist keeps no content field: the read
    confirms the server answers for the named section and serves its
    name only.
    """

    section_name: str


class DashboardConfigurationPageView(BaseModel):
    """The requested dashboard configuration page by name.

    Dashboard configuration pages are dashboard- and plugin-defined and
    can hold credentials, so the allowlist keeps no content field.
    """

    page_name: str | None = None


class ConfigurationPagesView(BaseModel):
    """The configuration-page query this read answered.

    The page catalogue is dashboard-defined, so the allowlist keeps no
    content field: the read serves the filter it answered with.
    """

    main_menu_only: bool = False


class PluginConfigurationView(BaseModel):
    """The requested plugin's configuration by plugin id.

    A plugin's configuration is plugin-defined free-form and can hold
    credentials (an API key, a shared secret), so the allowlist keeps no
    content field: the read confirms the plugin answers and serves the
    plugin id only.
    """

    plugin_id: str


class TmdbClientConfigurationView(BaseModel):
    """The TMDb image provider whose client configuration was read.

    The option content is server-defined and can hold credentials, so
    the allowlist keeps no content field.
    """

    provider_name: str = "tmdb"


# --- Provider-list reads ---------------------------------------------------


class AuthProviderListView(BaseModel):
    """The authentication provider names.

    Only scalar provider names are served; a structured descriptor from
    this endpoint is server-defined and can hold credentials, so it is
    dropped, never passed through.
    """

    providers: list[str] = Field(default_factory=list)


class RemoteImageProviderView(BaseModel):
    """One remote image provider: its name and the image types it serves."""

    name: str | None = None
    supported_images: list[str] = Field(default_factory=list)


class RemoteImageProviderListView(BaseModel):
    """The remote image providers available for one item."""

    providers: list[RemoteImageProviderView] = Field(default_factory=list)


class DefaultListingProviderView(BaseModel):
    """The default listings provider, allowlisted to safe facts.

    The endpoint also carries the provider's username and password; the
    allowlist never keeps them (nor the listing id, the file-system path
    or the user agent).
    """

    provider_type: str | None = None
    country: str | None = None
    preferred_language: str | None = None
    enable_all_tuners: bool = True


def build_system_configuration_view(raw: Any) -> SystemConfigurationView:
    """The upstream application configuration, picked by allowlist."""
    config = raw if isinstance(raw, dict) else {}
    return SystemConfigurationView(
        server_name=config.get("ServerName"),
        ui_culture=config.get("UICulture"),
        preferred_metadata_language=config.get("PreferredMetadataLanguage"),
        metadata_country_code=config.get("MetadataCountryCode"),
        is_startup_wizard_completed=config.get("IsStartupWizardCompleted"),
        cache_size=config.get("CacheSize"),
        library_monitor_delay=config.get("LibraryMonitorDelay"),
        remote_client_bitrate_limit=config.get("RemoteClientBitrateLimit"),
    )


def build_startup_configuration_view(raw: Any) -> StartupConfigurationView:
    """The upstream startup wizard configuration, picked by allowlist."""
    config = raw if isinstance(raw, dict) else {}
    return StartupConfigurationView(
        server_name=config.get("ServerName"),
        ui_culture=config.get("UICulture"),
        metadata_country_code=config.get("MetadataCountryCode"),
        preferred_metadata_language=config.get("PreferredMetadataLanguage"),
    )


def build_named_configuration_view(raw: Any, key: str) -> NamedConfigurationView:
    """The named-section read receipt; the section content is not served."""
    return NamedConfigurationView(section_name=str(key))


def build_dashboard_configuration_page_view(
    raw: Any, name: str | None
) -> DashboardConfigurationPageView:
    """The dashboard-page read receipt; the page content is not served."""
    return DashboardConfigurationPageView(page_name=None if name is None else str(name))


def build_configuration_pages_view(
    raw: Any, enable_in_main_menu: bool | None
) -> ConfigurationPagesView:
    """The configuration-page read receipt; the page content is not served."""
    return ConfigurationPagesView(main_menu_only=bool(enable_in_main_menu))


def build_plugin_configuration_view(
    raw: Any, plugin_id: str
) -> PluginConfigurationView:
    """The plugin-configuration read receipt; the plugin content is not served."""
    return PluginConfigurationView(plugin_id=str(plugin_id))


def build_tmdb_client_configuration_view(raw: Any) -> TmdbClientConfigurationView:
    """The TMDb client-configuration read receipt; the options are not served."""
    return TmdbClientConfigurationView()


def build_auth_provider_list_view(raw: Any) -> AuthProviderListView:
    """The upstream provider list, scalar names only."""
    items = raw if isinstance(raw, list) else []
    return AuthProviderListView(
        providers=[name for name in items if isinstance(name, str)]
    )


def build_remote_image_provider_list_view(
    raw: Any,
) -> RemoteImageProviderListView:
    """The upstream provider list, the image-provider fields picked."""
    items = raw if isinstance(raw, list) else []
    providers: list[RemoteImageProviderView] = []
    for item in items:
        if isinstance(item, dict):
            providers.append(
                RemoteImageProviderView(
                    name=item.get("Name"),
                    supported_images=[
                        str(image_type)
                        for image_type in item.get("SupportedImages") or []
                    ],
                )
            )
        elif isinstance(item, str):
            providers.append(RemoteImageProviderView(name=item))
    return RemoteImageProviderListView(providers=providers)


def build_default_listing_provider_view(raw: Any) -> DefaultListingProviderView:
    """The upstream listings provider info, picked by allowlist."""
    config = raw if isinstance(raw, dict) else {}
    return DefaultListingProviderView(
        provider_type=config.get("Type"),
        country=config.get("Country"),
        preferred_language=config.get("PreferredLanguage"),
        enable_all_tuners=bool(config.get("EnableAllTuners", True)),
    )

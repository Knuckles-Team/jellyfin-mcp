# Hand-served credential-capable reads: the closed fixed-field views and the
# destructive real-content reads.
#
# Why hand-served: scion-sdk 0.17.1 derives a generated operation tool's
# output schema from plain-JSON return hints only; a client method that
# returns a pydantic model is served without a schema, so the closed named
# view would never reach the wire. The connector therefore hides these
# operations from the generated surface (the client methods are private)
# and serves each tool here with an explicit effect annotation and the
# model as its return type, so the served output_schema carries the
# model's properties. scion-sdk 0.18 serves the model hint itself; the
# fleet moves to it at landing.
#
# Row CONN-JELLYFIN-MCP-R013 (no hollow models): a read whose content is
# free-form or can hold credentials is served here DESTRUCTIVE with the
# real upstream content behind the owner-approval gate — never narrowed to
# an id or a name, which would delete the tool's function. A read whose
# content is fixed and known keeps its closed allowlist view.

from typing import Any

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from scion_sdk.mcp.concurrency import run_blocking

from jellyfin_mcp.api_views import (
    AuthProviderListView,
    DefaultListingProviderView,
    RemoteImageProviderListView,
    SsoProviderListView,
    SsoProvidersView,
    StartupConfigurationView,
    SystemConfigurationView,
)
from jellyfin_mcp.auth import get_client, get_sso_client

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False}
# The destructive effect of the credential-capable free-form reads
# (CONN-JELLYFIN-MCP-R013) and of jellyfin_get_password_reset_providers:
# the owner-approval gate. The reads carry no write token in their names,
# so the served declaration is what carries the effect.
DESTRUCTIVE = {"readOnlyHint": False, "destructiveHint": True}


def register_closed_read_views(mcp: FastMCP) -> None:
    """Register the credential-capable reads with their closed views."""

    @mcp.tool(tags={"sso", "read"}, annotations=READ_ONLY)
    async def jellyfin_get_sso_providers(
        client=Depends(get_sso_client),
    ) -> SsoProvidersView:
        """GET /sso/OID/Get — the providers, each with the client secret removed.

        CONN-JELLYFIN-MCP-R010: the served shape is the closed allowlist
        view ``SsoProvidersView``; the client secret never enters it.
        """
        return await run_blocking(client._get_sso_providers)

    @mcp.tool(tags={"sso", "read"}, annotations=READ_ONLY)
    async def jellyfin_sso_list_providers(
        client=Depends(get_sso_client),
    ) -> SsoProviderListView:
        """GET /sso/OID/Get — read the single sign-on providers.

        Each provider is returned with the client secret removed, as a
        closed allowlist row (CONN-JELLYFIN-MCP-R010).
        """
        return await run_blocking(client._sso_list_providers)

    @mcp.tool(tags={"read", "config"}, annotations=READ_ONLY)
    async def jellyfin_get_configuration(
        client=Depends(get_client),
    ) -> SystemConfigurationView:
        """GET /System/Configuration — the application configuration.

        The served shape is the closed allowlist view
        ``SystemConfigurationView``; a new upstream configuration field
        cannot leak through.
        """
        return await run_blocking(client._get_configuration)

    @mcp.tool(tags={"write", "config"}, annotations=DESTRUCTIVE)
    async def jellyfin_get_named_configuration(
        key: str,
        client=Depends(get_client),
    ) -> Any:
        """GET /System/Configuration/{key} — a named configuration.

        Served destructive (CONN-JELLYFIN-MCP-R013): the section content is
        server- and section-defined free-form and can hold credentials, so
        the tool returns the real upstream content; the destructive effect
        is the owner-approval gate.
        """
        return await run_blocking(client._get_named_configuration, key)

    @mcp.tool(tags={"write", "config"}, annotations=DESTRUCTIVE)
    async def jellyfin_get_dashboard_configuration_page(
        name: str | None = None,
        client=Depends(get_client),
    ) -> Any:
        """GET /web/ConfigurationPage — a dashboard configuration page.

        Served destructive (CONN-JELLYFIN-MCP-R013): dashboard pages are
        dashboard- and plugin-defined free-form and can hold credentials, so
        the tool returns the real upstream content; the destructive effect
        is the owner-approval gate.
        """
        return await run_blocking(client._get_dashboard_configuration_page, name)

    @mcp.tool(tags={"write", "config"}, annotations=DESTRUCTIVE)
    async def jellyfin_get_configuration_pages(
        enable_in_main_menu: bool | None = None,
        client=Depends(get_client),
    ) -> Any:
        """GET /web/ConfigurationPages — the configuration pages.

        Served destructive (CONN-JELLYFIN-MCP-R013): the page catalogue is
        dashboard-defined free-form and can hold credentials, so the tool
        returns the real upstream content; the destructive effect is the
        owner-approval gate.
        """
        return await run_blocking(client._get_configuration_pages, enable_in_main_menu)

    @mcp.tool(tags={"write", "config"}, annotations=DESTRUCTIVE)
    async def jellyfin_get_plugin_configuration(
        plugin_id: str,
        client=Depends(get_client),
    ) -> Any:
        """GET /Plugins/{pluginId}/Configuration — a plugin's configuration.

        Served destructive (CONN-JELLYFIN-MCP-R013): a plugin's configuration
        is plugin-defined free-form and can hold credentials (an API key, a
        shared secret), so the tool returns the real upstream content; the
        destructive effect is the owner-approval gate.
        """
        return await run_blocking(client._get_plugin_configuration, plugin_id)

    @mcp.tool(tags={"read", "config"}, annotations=READ_ONLY)
    async def jellyfin_get_startup_configuration(
        client=Depends(get_client),
    ) -> StartupConfigurationView:
        """GET /Startup/Configuration — the startup wizard configuration.

        The served shape is the closed allowlist view
        ``StartupConfigurationView``.
        """
        return await run_blocking(client._get_startup_configuration)

    @mcp.tool(tags={"write", "config"}, annotations=DESTRUCTIVE)
    async def jellyfin_tmdb_client_configuration(
        client=Depends(get_client),
    ) -> Any:
        """GET /Tmdb/ClientConfiguration — the TMDb client configuration.

        Served destructive (CONN-JELLYFIN-MCP-R013): the option content is
        server-defined and can hold credentials, so the tool returns the
        real upstream content; the destructive effect is the owner-approval
        gate.
        """
        return await run_blocking(client._tmdb_client_configuration)

    @mcp.tool(tags={"read", "auth"}, annotations=READ_ONLY)
    async def jellyfin_get_auth_providers(
        client=Depends(get_client),
    ) -> AuthProviderListView:
        """GET /Auth/Providers — the authentication providers.

        The endpoint serves fixed NameIdPair rows; the served shape is the
        closed view of the rows' real fixed non-secret fields (name and id),
        so nothing the endpoint serves is dropped (CONN-JELLYFIN-MCP-R013).
        """
        return await run_blocking(client._get_auth_providers)

    @mcp.tool(tags={"write", "auth"}, annotations=DESTRUCTIVE)
    async def jellyfin_get_password_reset_providers(
        client=Depends(get_client),
    ) -> Any:
        """GET /Auth/PasswordResetProviders — the password reset providers.

        Served destructive: the effect-check write-token rule serves this
        read only with a destructive declaration (the tool name carries
        "reset"), and the endpoint's response shape is defined by an
        external openapi document, not the Jellyfin core source, so no
        field model would be honest.
        """
        return await run_blocking(client._get_password_reset_providers)

    @mcp.tool(tags={"read", "library"}, annotations=READ_ONLY)
    async def jellyfin_get_remote_image_providers(
        item_id: str,
        client=Depends(get_client),
    ) -> RemoteImageProviderListView:
        """GET /Items/{itemId}/RemoteImages/Providers — the remote image providers.

        The served shape is the closed allowlist view
        ``RemoteImageProviderListView``.
        """
        return await run_blocking(client._get_remote_image_providers, item_id)

    @mcp.tool(tags={"read", "live-tv"}, annotations=READ_ONLY)
    async def jellyfin_get_default_listing_provider(
        client=Depends(get_client),
    ) -> DefaultListingProviderView:
        """GET /LiveTv/ListingProviders/Default — the default listings provider.

        The endpoint also carries the provider's username and password;
        the served shape is the allowlist view
        ``DefaultListingProviderView``, which never keeps them.
        """
        return await run_blocking(client._get_default_listing_provider)

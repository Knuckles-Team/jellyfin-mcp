"""Every tool this branch serves carries its declared effect, explicitly."""

import asyncio

import pytest

from jellyfin_mcp.connector_contracts import COMPOSITES, composite_tools

#: The explicit effect table: served tool -> (kind, client method). Every
#: write this branch serves is declared destructive; every read is served
#: read-only.
EFFECTS: dict[str, tuple[str, str]] = {
    "jellyfin_add_sso_provider_config": ("write", "add_sso_provider_config"),
    "jellyfin_ensure_user": ("write", "ensure_user"),
    "jellyfin_find_user": ("read", "find_user"),
    "jellyfin_get_auth_providers": ("read", "_get_auth_providers"),
    "jellyfin_get_configuration": ("read", "_get_configuration"),
    "jellyfin_get_configuration_pages": ("write", "_get_configuration_pages"),
    "jellyfin_get_dashboard_configuration_page": (
        "write",
        "_get_dashboard_configuration_page",
    ),
    "jellyfin_get_default_listing_provider": (
        "read",
        "_get_default_listing_provider",
    ),
    "jellyfin_get_named_configuration": ("write", "_get_named_configuration"),
    "jellyfin_get_password_reset_providers": (
        "write",
        "_get_password_reset_providers",
    ),
    "jellyfin_get_plugin_configuration": ("write", "_get_plugin_configuration"),
    "jellyfin_get_remote_image_providers": ("read", "_get_remote_image_providers"),
    "jellyfin_get_sso_providers": ("read", "_get_sso_providers"),
    "jellyfin_get_startup_configuration": ("read", "_get_startup_configuration"),
    "jellyfin_match_songs": ("read", "match_songs"),
    "jellyfin_reconcile_playlist": ("write", "reconcile_playlist"),
    "jellyfin_sso_link_user": ("write", "sso_link_user"),
    "jellyfin_sso_list_providers": ("read", "_sso_list_providers"),
    "jellyfin_sso_unlink_user": ("write", "sso_unlink_user"),
    "jellyfin_tmdb_client_configuration": ("write", "_tmdb_client_configuration"),
}


@pytest.mark.spec("CONN-JELLYFIN-MCP-R003.1")
# spec: CONN-JELLYFIN-MCP-R003.1
def test_every_touched_tool_serves_its_declared_effect() -> None:
    """The served tools this branch added or changed carry explicit effects.

    The server is built offline and its served tools enumerated: every write
    in the table is served destructive and declared with
    @destructive_operation, every read is served read-only, every
    composite-marked client tool is declared in COMPOSITES, and each
    declaration names the effect the served tool carries.
    """
    from scion_sdk.connector import build_server
    from scion_sdk.mcp.destructive import is_declared_destructive

    from jellyfin_mcp.api.api_client_sso import SsoClient
    from jellyfin_mcp.api_client import Api

    _, mcp = build_server(
        "jellyfin_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )

    async def collect():
        return {tool.name: tool for tool in await mcp.list_tools()}

    served = asyncio.run(collect())

    # The table covers the tools this branch touched, and all are served.
    assert set(EFFECTS) <= set(served)

    for tool, (kind, method) in sorted(EFFECTS.items()):
        annotations = served[tool].annotations
        assert annotations is not None, f"{tool} serves no effect annotation"
        owner = getattr(Api, method, None) or getattr(SsoClient, method, None)
        assert owner is not None, f"{tool} names no client method"
        if kind == "write":
            assert annotations.destructive_hint is True
            assert is_declared_destructive(owner) is True
        else:
            assert annotations.read_only_hint is True
            assert annotations.destructive_hint is False

    # No served composite escapes the contract (R003.1).
    marked = set(composite_tools((Api, SsoClient)))
    declared = {entry.tool for entry in COMPOSITES}
    assert marked <= declared

    # Every declaration names the effect the served tool carries.
    for entry in COMPOSITES:
        assert entry.tool in served, f"{entry.tool} is declared but not served"
        assert EFFECTS[entry.tool][0] == ("write" if entry.writes else "read")
        annotations = served[entry.tool].annotations
        assert annotations.destructive_hint is entry.writes

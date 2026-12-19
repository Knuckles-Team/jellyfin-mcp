# Hand-served closed reads: the credential-capable reads served with named,
# allowlisted output views.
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

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from scion_sdk.mcp.concurrency import run_blocking

from jellyfin_mcp.api_views import SsoProviderListView, SsoProvidersView
from jellyfin_mcp.auth import get_sso_client

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False}


def register_closed_read_tools(mcp: FastMCP) -> None:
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

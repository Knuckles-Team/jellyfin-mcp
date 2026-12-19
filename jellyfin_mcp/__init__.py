#!/usr/bin/env python
"""Jellyfin MCP client package initialization.

CONCEPT:JF-OS.governance.lazy-initialization — Lazy Initialization
"""

from scion_sdk.connector import Connector

from jellyfin_mcp.api.api_client_sso import SsoClient
from jellyfin_mcp.api_client import Api
from jellyfin_mcp.auth import get_client, get_sso_client
from jellyfin_mcp.closed_reads import register_closed_read_tools
from jellyfin_mcp.connector_contracts import validate_composites

#: Operations the SDK refuses to serve unless they declare the owner-approval
#: flag (SCION-SCM-R003.3): every non-read method whose name holds the
#: ``merge`` token.
OWNER_APPROVAL_OPERATIONS: tuple[str, ...] = ("merge_versions",)

#: The connector serves no composite tool that ``COMPOSITES`` does not declare
#: (CONN-JELLYFIN-MCP-R003.1): an undeclared one refuses the surface load.
validate_composites((Api, SsoClient))

connector = Connector(
    verbose_targets=(
        {
            "client_cls": Api,
            "get_client": get_client,
            "manifest": [
                {"method": method, "owner_approval_required": True}
                for method in OWNER_APPROVAL_OPERATIONS
            ],
        },
        {
            "client_cls": SsoClient,
            "get_client": get_sso_client,
        },
    ),
    verbose_register=register_closed_read_tools,
    tools="jellyfin_mcp.mcp_server",
    instructions="jellyfin-mcp MCP Server — one tool per API operation.",
)

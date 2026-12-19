"""CONN-JELLYFIN-MCP-R003.1: composite tools are typed and declared, never routed."""

import asyncio

import pytest

from jellyfin_mcp.connector_contracts import composite


class UndeclaredClient:
    """A client whose composite method no declaration covers."""

    @composite
    def join_operations(self) -> dict:
        """GET /demo Join two operations into one call."""
        return {}


@pytest.mark.spec("CONN-JELLYFIN-MCP-R003.1")
# spec: CONN-JELLYFIN-MCP-R003.1
def test_composites_are_declared_and_none_is_a_router() -> None:
    """Every served composite is declared in the contract and none is a router.

    The declaration tuple, the composite mark and the load-time validation are
    checked against the served surface, and an undeclared composite is refused.
    """
    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.exceptions import RefusalError

    from jellyfin_mcp.api_client import Api
    from jellyfin_mcp.connector_contracts import COMPOSITES, validate_composites

    _, mcp = build_server("jellyfin_mcp", command_args=[])

    async def collect():
        async with Client(mcp) as client:
            return await client.list_tools()

    served = {tool.name: tool for tool in asyncio.run(collect())}

    # The served surface carries no undeclared composite (CONN-JELLYFIN-MCP-R003.1).
    validate_composites((Api,), served=set(served))

    # Every declaration names a served jellyfin tool, lists the operations it
    # calls, and the tool takes typed arguments: no action router, no params_json.
    for entry in COMPOSITES:
        assert entry.tool.startswith("jellyfin_"), "a composite keeps the prefix"
        assert entry.calls, f"{entry.tool} declares no operations"
        assert entry.tool in served, f"{entry.tool} is declared but not served"
        properties = (served[entry.tool].input_schema or {}).get("properties", {})
        assert "action" not in properties
        assert "params_json" not in properties
        for called in entry.calls:
            assert called in served, f"{entry.tool} calls the unserved {called}"

    # A client method marked composite without a declaration refuses the surface.
    with pytest.raises(RefusalError) as refusal:
        validate_composites((UndeclaredClient,), served=["jellyfin_join_operations"])
    assert refusal.value.reason == "COMPOSITE_UNDECLARED"

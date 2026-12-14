"""CONN-JELLYFIN-MCP-R007: the library read carries the media-library-link key edge."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from scion_sdk.ingest import ContractSource
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.ingest.source_sync import SourceSyncRunner
from scion_sdk.links import declaration_problem, get_contract, key_node_id, normalize_key

from jellyfin_mcp.api.api_client_library import LibraryClient

pytestmark = pytest.mark.spec("CONN-JELLYFIN-MCP-R007")

CONTRACT_NAME = "media-library-link"


class _Session:
    """Serves ``jellyfin_get_items`` from the real client method over a recorded reply."""

    def __init__(self, reply: dict[str, Any]) -> None:
        self._client = LibraryClient(base_url="http://127.0.0.1:1/")
        self._client.request = MagicMock(return_value=reply)

    async def call_tool(self, name: str, arguments: Any) -> Any:
        assert name == "jellyfin_get_items"
        return self._client.get_items()

    async def tool_is_read_only(self, name: str) -> bool:
        return True


class _Ingest:
    def __init__(self) -> None:
        self.changes: list[Any] = []

    async def submit(self, binding: Any, changes: Any) -> Any:
        self.changes.append(changes)
        return SimpleNamespace(batch_digest="d" * 64)


class _Checkpoints:
    def __init__(self) -> None:
        from scion_sdk.ingest.source_sync import SourceCheckpointState

        self._state = SourceCheckpointState

    async def load(self, connector: str, source_id: str) -> Any:
        return self._state(connector=connector, source_id=source_id), 0

    async def store(self, state: Any, version: int) -> int:
        return version + 1


def _sync(items: list[dict[str, Any]]) -> tuple[Any, Any]:
    declaration = load_declaration("jellyfin_mcp")
    spec = next(s for s in declaration.sources if s.source_id == "jellyfin-library")
    ingest = _Ingest()
    runner = SourceSyncRunner(
        connector="jellyfin-mcp",
        server="jellyfin-mcp",
        session=_Session({"Items": items}),
        ingest=ingest,
        checkpoints=_Checkpoints(),
        contract=ContractSource(digest="0" * 64),
    )
    report = asyncio.run(runner.sync(spec, mode="full"))
    return report, ingest


def _item(item_id: str, name: str, year: Any, kind: str = "Movie") -> dict[str, Any]:
    return {
        "Id": item_id,
        "Name": name,
        "Type": kind,
        "ProductionYear": year,
        "DateCreated": "2026-01-01T00:00:00Z",
    }


def test_the_declared_edge_names_the_contract_and_the_peer_role() -> None:
    declaration = load_declaration("jellyfin_mcp")
    spec = next(s for s in declaration.sources if s.source_id == "jellyfin-library")
    (edge,) = spec.edges
    assert (edge.contract, edge.role, edge.relationship) == (
        CONTRACT_NAME,
        "peer",
        "hasLinkKey",
    )
    assert declaration_problem(CONTRACT_NAME, "peer", spec.record_type) is None


def test_an_item_carries_the_key_the_contract_mints() -> None:
    report, ingest = _sync([_item("a1", "Heat", 1995)])
    contract = get_contract(CONTRACT_NAME)
    key = normalize_key(contract, "movie|Heat|1995")
    node = key_node_id(contract, key)
    (changes,) = ingest.changes
    edges = [(r.source.id, r.target, r.relationship) for r in changes.relationships]
    assert edges == [("a1", node, "hasLinkKey")]
    key_nodes = {e.id: e for e in changes.entities if e.node_type == "LinkKey"}
    assert key_nodes[node].properties == {"contract": CONTRACT_NAME, "key": key}
    assert report.link_refusals == 0


def test_title_case_and_punctuation_reach_the_same_key_node() -> None:
    _, ingest = _sync([_item("a1", "Heat", 1995), _item("b2", "  HEAT! ", 1995)])
    (changes,) = ingest.changes
    targets = {r.target for r in changes.relationships}
    assert len(targets) == 1
    assert len(changes.relationships) == 2


def test_an_audiobook_shares_the_book_kind() -> None:
    _, ingest = _sync([_item("a1", "Dune", 1965, kind="AudioBook")])
    contract = get_contract(CONTRACT_NAME)
    (changes,) = ingest.changes
    (edge,) = changes.relationships
    assert edge.target == key_node_id(contract, normalize_key(contract, "book|Dune|1965"))


def test_an_unusable_key_is_refused_for_that_edge_only() -> None:
    report, ingest = _sync(
        [_item("a1", "Heat", 1995), _item("b2", "Heat", 95), _item("c3", "Ronin", None)]
    )
    assert report.state == "completed"
    assert report.link_refusals == 1
    assert [s.record_id for s in report.link_refusal_samples] == ["b2"]
    assert report.link_refusal_samples[0].code == "LINK_KEY_INVALID"
    (changes,) = ingest.changes
    assert {r.source.id for r in changes.relationships} == {"a1"}
    assert {e.id for e in changes.entities if e.node_type == "media"} == {
        "a1",
        "b2",
        "c3",
    }


def test_the_served_resource_carries_the_contract_edge() -> None:
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server

    _, mcp = build_server("jellyfin_mcp", command_args=[])

    async def read() -> Any:
        async with Client(mcp) as client:
            return json.loads((await client.read_resource("connector://resources"))[0].text)

    served = asyncio.run(read())
    source = next(s for s in served["sources"] if s["source_id"] == "jellyfin-library")
    (edge,) = source["edges"]
    assert (edge["contract"], edge["role"], edge["relationship"]) == (
        CONTRACT_NAME,
        "peer",
        "hasLinkKey",
    )

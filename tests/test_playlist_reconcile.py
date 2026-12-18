"""CONN-JELLYFIN-MCP-R012: reconcile is idempotent, ordered and refuses non-audio."""

import asyncio

import pytest
from scion_sdk.exceptions import RefusalError

from jellyfin_mcp.api.api_client_media import MediaClient


class RecordedJellyfin(MediaClient):
    """The playlist state as a recorded fixture: one request method."""

    def __init__(self):
        self.items = {
            "song-1": {"Id": "song-1", "Name": "First Song", "Type": "Audio"},
            "song-2": {"Id": "song-2", "Name": "Second Song", "Type": "Audio"},
            "song-3": {"Id": "song-3", "Name": "Third Song", "Type": "Audio"},
            "movie-1": {"Id": "movie-1", "Name": "A Movie", "Type": "Movie"},
        }
        self.playlists: list[dict] = []
        self.entries: dict[str, list[str]] = {}
        self.writes: list[tuple[str, str, dict | None]] = []
        self._next = 0

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None,
        json_data: dict | None = None,
    ):
        params = params or {}
        if method == "GET" and endpoint == "/Items":
            if "includeItemTypes" in params:
                return {"Items": [dict(playlist) for playlist in self.playlists]}
            return {
                "Items": [
                    dict(self.items[item_id])
                    for item_id in params.get("ids") or []
                    if item_id in self.items
                ]
            }
        if method == "POST" and endpoint == "/Playlists":
            self.writes.append((method, endpoint, params))
            self._next += 1
            playlist = {"Id": f"pl-{self._next}", "Name": params.get("name")}
            self.playlists.append(playlist)
            self.entries[playlist["Id"]] = []
            return dict(playlist)
        if endpoint.startswith("/Playlists/") and endpoint.endswith("/Items"):
            playlist_id = endpoint[len("/Playlists/") : -len("/Items")]
            if method == "GET":
                return {
                    "Items": [
                        dict(self.items[item_id])
                        for item_id in self.entries.get(playlist_id, [])
                    ]
                }
            if method == "POST":
                self.writes.append((method, endpoint, params))
                self.entries.setdefault(playlist_id, []).extend(params.get("ids") or [])
                return {"status": "Ok"}
            if method == "DELETE":
                self.writes.append((method, endpoint, params))
                drop = set(params.get("entryIds") or [])
                self.entries[playlist_id] = [
                    item_id
                    for item_id in self.entries[playlist_id]
                    if item_id not in drop
                ]
                return None
        if method == "POST" and "/Move/" in endpoint:
            self.writes.append((method, endpoint, None))
            _, _, playlist_id, _, item_id, _, new_index = endpoint.split("/")
            entries = self.entries[playlist_id]
            entries.remove(item_id)
            entries.insert(int(new_index), item_id)
            return None
        raise AssertionError(f"unexpected request: {method} {endpoint}")


MIX = [
    {"item_id": "song-2"},
    {"pending": "the closing take"},
    {"item_id": "song-1"},
]

ORDERED = [
    {"item_id": "song-2"},
    {"item_id": "song-3"},
    {"item_id": "song-1"},
]


@pytest.mark.spec("CONN-JELLYFIN-MCP-R012")
# spec: CONN-JELLYFIN-MCP-R012
def test_reconcile_is_idempotent_ordered_and_refuses_non_audio() -> None:
    """The playlist holds the wanted items in the requested order.

    The confirmation gate holds every write until the call confirms, a
    repeat call changes nothing, a pending line now resolved completes the
    playlist in place, unrelated items stay after the requested ones unless
    remove_others is true, and each typed refusal of the row fires before
    any write.
    """
    from fastmcp import Client, FastMCP

    from scion_sdk.mcp.method_tools import register_method_tools

    from jellyfin_mcp import OWNER_APPROVAL_OPERATIONS

    server = RecordedJellyfin()
    mcp = FastMCP("jellyfin-under-test")
    # The same owner-approval manifest the connector declares, so the
    # merge-approval rule holds for the whole client under test.
    register_method_tools(
        mcp,
        MediaClient,
        lambda: server,
        prefix="jellyfin",
        manifest=[
            {"method": method, "owner_approval_required": True}
            for method in OWNER_APPROVAL_OPERATIONS
        ],
    )

    async def call(arguments: dict):
        async with Client(mcp) as client:
            return (
                await client.call_tool("jellyfin_reconcile_playlist", arguments)
            ).structured_content

    # An unapproved call changes nothing: the gate holds the writes.
    unconfirmed = asyncio.run(
        call({"playlist_name": "Evening Mix", "lines": MIX})
    )
    assert unconfirmed["cancelled"] is True
    assert server.writes == []
    assert server.playlists == []

    # Confirmed: the playlist is created, the two items added in the
    # requested order and the pending line reports pending.
    first = asyncio.run(
        call({"playlist_name": "Evening Mix", "lines": MIX, "confirm": True})
    )
    assert first["created"] is True
    assert first["changed"] is True
    playlist_id = first["playlist_id"]
    assert first["lines"][0]["action"] == "added"
    assert first["lines"][0]["position"] == 0
    assert first["lines"][1]["action"] == "pending"
    assert first["lines"][1]["position"] is None
    assert first["lines"][2]["action"] == "added"
    assert first["lines"][2]["position"] == 1
    assert server.entries[playlist_id] == ["song-2", "song-1"]
    # One create and one add call per batch.
    assert [write[0] for write in server.writes] == ["POST", "POST"]
    assert server.writes[1][2]["ids"] == ["song-2", "song-1"]

    # A repeat call with the same input changes nothing.
    repeat = asyncio.run(
        call({"playlist_name": "Evening Mix", "lines": MIX, "confirm": True})
    )
    assert repeat["created"] is False
    assert repeat["changed"] is False
    assert "nothing changed" in repeat["message"]
    assert len(server.writes) == 2
    assert server.entries[playlist_id] == ["song-2", "song-1"]

    # The pending line now resolved completes the playlist in place:
    # song-3 is added and moved into the requested relative order.
    resolved = asyncio.run(
        call(
            {
                "playlist_name": "Evening Mix",
                "lines": ORDERED,
                "confirm": True,
            }
        )
    )
    assert resolved["changed"] is True
    assert resolved["lines"][1]["action"] == "added"
    assert resolved["lines"][1]["position"] == 1
    assert resolved["lines"][2]["action"] == "kept"
    assert resolved["lines"][2]["position"] == 2
    assert server.entries[playlist_id] == ["song-2", "song-3", "song-1"]
    # One move per displaced item.
    moves = [write for write in server.writes if "/Move/" in write[1]]
    assert len(moves) == 1
    assert moves[0][1].endswith("/song-3/Move/1")

    # A repeat of the resolved call changes nothing.
    again = asyncio.run(
        call(
            {
                "playlist_name": "Evening Mix",
                "lines": ORDERED,
                "confirm": True,
            }
        )
    )
    assert again["changed"] is False
    assert len(server.writes) == 4

    # An unrelated item stays after the requested ones.
    server.entries[playlist_id].append("movie-1")
    kept = asyncio.run(
        call(
            {
                "playlist_name": "Evening Mix",
                "lines": [{"item_id": "song-1"}, {"item_id": "song-2"}],
                "confirm": True,
            }
        )
    )
    assert kept["changed"] is True
    assert [other["item_id"] for other in kept["others"]] == ["song-3", "movie-1"]
    assert all(other["action"] == "kept" for other in kept["others"])
    assert server.entries[playlist_id][:2] == ["song-1", "song-2"]
    assert server.entries[playlist_id][-1] == "movie-1"

    # remove_others takes the unrelated items out.
    trimmed = asyncio.run(
        call(
            {
                "playlist_name": "Evening Mix",
                "lines": [{"item_id": "song-1"}, {"item_id": "song-2"}],
                "remove_others": True,
                "confirm": True,
            }
        )
    )
    assert trimmed["changed"] is True
    assert [other["action"] for other in trimmed["others"]] == [
        "removed",
        "removed",
    ]
    assert all(other["position"] is None for other in trimmed["others"])
    assert server.entries[playlist_id] == ["song-1", "song-2"]

    # The typed refusals of the row, each before any write.
    writes_before = len(server.writes)

    with pytest.raises(RefusalError) as not_audio:
        server.reconcile_playlist("Evening Mix", [{"item_id": "movie-1"}])
    assert not_audio.value.reason == "ITEM_NOT_AUDIO"

    with pytest.raises(RefusalError) as unknown:
        server.reconcile_playlist("Evening Mix", [{"item_id": "no-such-item"}])
    assert unknown.value.reason == "ITEM_UNKNOWN"

    server.playlists.append({"Id": "pl-twin", "Name": "Evening Mix"})
    server.entries["pl-twin"] = []
    with pytest.raises(RefusalError) as ambiguous:
        server.reconcile_playlist("Evening Mix", [{"item_id": "song-1"}])
    assert ambiguous.value.reason == "PLAYLIST_AMBIGUOUS"

    with pytest.raises(RefusalError) as empty_name:
        server.reconcile_playlist("   ", [{"item_id": "song-1"}])
    assert empty_name.value.reason == "PLAYLIST_NAME_INVALID"

    with pytest.raises(RefusalError) as bad_line:
        server.reconcile_playlist("Evening Mix", [{"item_id": "song-1"}, {"note": "x"}])
    assert bad_line.value.reason == "INVALID_ARGUMENT"

    assert len(server.writes) == writes_before
    assert server.entries[playlist_id] == ["song-1", "song-2"]

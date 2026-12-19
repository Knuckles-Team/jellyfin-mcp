"""CONN-JELLYFIN-MCP-R011: song matches are deterministic and near ties are ambiguous."""

import asyncio
import unicodedata

import pytest
from scion_sdk.exceptions import RefusalError

from jellyfin_mcp.api.api_client_library import LibraryClient


def _plain(text) -> str:
    """The accent-folded, case-folded text a server search matches against."""
    text = unicodedata.normalize("NFKD", str(text))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.casefold()


class RecordedJellyfin(LibraryClient):
    """The audio library as a recorded fixture: one request method."""

    def __init__(self):
        self.items = [
            {
                "Id": "song-1",
                "Name": "Blue Monday",
                "Album": "The Bridges",
                "Artists": ["Erasure"],
                "Type": "Audio",
            },
            {
                "Id": "song-2",
                "Name": "Blue Monday (Live)",
                "Album": "Live in Berlin",
                "Artists": ["Erasure"],
                "Type": "Audio",
            },
            {
                "Id": "song-3",
                "Name": "Blue Monday [Remastered 2020]",
                "Album": "The Singles",
                "Artists": ["Erasure"],
                "Type": "Audio",
            },
            {
                "Id": "song-7",
                "Name": "Halo",
                "Album": "I Am",
                "Artists": ["Beyoncé"],
                "Type": "Audio",
            },
        ]
        self.searches: list[str | None] = []

    def request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None,
        json_data: dict | None = None,
    ):
        if method != "GET" or endpoint != "/Items":
            raise AssertionError(f"unexpected request: {method} {endpoint}")
        params = params or {}
        self.searches.append(params.get("searchTerm"))
        term = _plain(params.get("searchTerm") or "")
        return {
            "Items": [
                dict(item)
                for item in self.items
                if not term
                or term in _plain(item.get("Name", ""))
                or any(term in _plain(name) for name in item.get("Artists") or [])
            ],
            "TotalRecordCount": len(self.items),
        }


SONGS = [
    {"title": "Halo", "artist": "BEYONCE"},
    {"title": "Blue Monday", "artist": "Erasure"},
    {"title": "Blue Monday", "artist": "Erasure", "version": "live"},
    {"title": "Blue Monday", "artist": "Erasure", "version": "original"},
    {"title": "Zebra", "artist": "Nonexistent"},
]


@pytest.mark.spec("CONN-JELLYFIN-MCP-R011")
# spec: CONN-JELLYFIN-MCP-R011
def test_matches_are_deterministic_and_near_ties_are_ambiguous() -> None:
    """Each line carries a status with its ranked candidates, and the same
    input always gives the same output.

    The matcher folds case and accents, drops feat. and bracketed notes,
    scores title, artist and version separately, and a near tie refuses
    to pick: two candidates inside the margin make the line ambiguous.
    """
    from fastmcp import Client, FastMCP
    from scion_sdk.mcp.method_tools import register_method_tools

    from jellyfin_mcp.song_match import fold

    # The folding rules the matcher compares with.
    assert fold("Beyoncé! — Àvec (feat. someone) [Remastered]") == "beyonce avec"

    server = RecordedJellyfin()
    mcp = FastMCP("jellyfin-under-test")
    register_method_tools(mcp, LibraryClient, lambda: server, prefix="jellyfin")

    async def call(arguments: dict):
        async with Client(mcp) as client:
            return (
                await client.call_tool("jellyfin_match_songs", arguments)
            ).structured_content

    # The same input and library always give the same output.
    result = asyncio.run(call({"songs": SONGS}))
    searches = list(server.searches)
    again = asyncio.run(call({"songs": SONGS}))
    assert again == result
    assert result["count"] == len(SONGS)
    lines = result["lines"]

    # Case and accents fold: the Halo line matches the one Beyoncé item.
    assert lines[0]["status"] == "matched"
    assert lines[0]["candidates"][0]["item_id"] == "song-7"

    # No version wanted: the three Blue Mondays sit inside the margin, so
    # the line is ambiguous and the tool never picks one.
    assert lines[1]["status"] == "ambiguous"
    assert len(lines[1]["candidates"]) == 3

    # A wanted version breaks the tie: the live take leads by the margin.
    assert lines[2]["status"] == "matched"
    winner = lines[2]["candidates"][0]
    assert winner["item_id"] == "song-2"
    assert winner["album"] == "Live in Berlin"
    assert winner["title_score"] == 1.0
    assert winner["artist_score"] == 1.0
    assert winner["version_score"] == 1.0
    assert winner["reasons"] == ["title 1.00", "artist 1.00", "version 1.00"]

    # The original take leads the same way; the live and remaster drops below.
    assert lines[3]["status"] == "matched"
    assert lines[3]["candidates"][0]["item_id"] == "song-1"

    # Nothing near means missing.
    assert lines[4]["status"] == "missing"
    assert lines[4]["candidates"] == []

    # One search per distinct artist, however many lines share it.
    assert searches.count("Erasure") == 1
    assert len(searches) == 3

    # The typed refusals of the row.
    with pytest.raises(RefusalError) as empty:
        server.match_songs([])
    assert empty.value.reason == "SONG_LIST_EMPTY"

    with pytest.raises(RefusalError) as invalid:
        server.match_songs([{"artist": "Erasure"}])
    assert invalid.value.reason == "SONG_LINE_INVALID"

    with pytest.raises(RefusalError) as not_a_line:
        server.match_songs(["not-a-line"])
    assert not_a_line.value.reason == "SONG_LINE_INVALID"

    with pytest.raises(RefusalError) as threshold:
        server.match_songs(SONGS, match_threshold=1.5)
    assert threshold.value.reason == "THRESHOLD_INVALID"

    with pytest.raises(RefusalError) as order:
        server.match_songs(SONGS, match_threshold=0.5, floor=0.9)
    assert order.value.reason == "THRESHOLD_INVALID"

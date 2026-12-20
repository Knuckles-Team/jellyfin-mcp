"""The song matcher: one pure scorer with no I/O (CONN-JELLYFIN-MCP-R011).

The module folds case, accents and punctuation, drops ``feat.`` and
bracketed remaster notes from the comparison, and scores title, artist
and version separately. Ranking and status live here too, so the same
input and library always give the same output.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any

#: The defaults the composite takes as arguments.
DEFAULT_MATCH_THRESHOLD = 0.75
DEFAULT_MARGIN = 0.10
DEFAULT_FLOOR = 0.40

_TITLE_WEIGHT = 0.5
_ARTIST_WEIGHT = 0.3
_VERSION_WEIGHT = 0.2

_NOTE = re.compile(r"[\(\[][^)\]]*[\)\]]")
_FEAT = re.compile(r"\bfeat\.?\b.*$", re.IGNORECASE)
_ORIGINAL = "original"


def fold(text: Any) -> str:
    """Fold case, accents and punctuation; drop feat. and bracketed notes."""
    text = _NOTE.sub(" ", str(text or ""))
    text = _FEAT.sub(" ", text)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def notes_of(text: Any) -> str:
    """The bracketed and parenthesised notes of a title, in order."""
    return " ".join(match.strip("()[]") for match in _NOTE.findall(str(text or "")))


def score_version(wanted: Any, notes: Any) -> float:
    """One version score: the wanted version against the item's notes."""
    wanted_fold = fold(wanted)
    notes_fold = fold(notes)
    if not wanted_fold:
        return 1.0
    if wanted_fold == _ORIGINAL:
        return 1.0 if not notes_fold else 0.0
    if not notes_fold:
        return 0.0
    return SequenceMatcher(None, wanted_fold, notes_fold).ratio()


def score_line(line: dict[str, Any], item: dict[str, Any]) -> dict[str, Any]:
    """The three scores of one line against one library item, with reasons."""
    title_score = SequenceMatcher(
        None, fold(line.get("title", "")), fold(item.get("Name", ""))
    ).ratio()
    wanted_artist = fold(line.get("artist", ""))
    artists = ", ".join(str(name) for name in item.get("Artists") or [])
    artist_score = (
        1.0
        if not wanted_artist
        else SequenceMatcher(None, wanted_artist, fold(artists)).ratio()
    )
    version_score = score_version(
        line.get("version", ""), notes_of(item.get("Name", ""))
    )
    return {
        "item_id": str(item.get("Id", "")),
        "album": item.get("Album"),
        "title_score": round(title_score, 6),
        "artist_score": round(artist_score, 6),
        "version_score": round(version_score, 6),
        "score": round(
            _TITLE_WEIGHT * title_score
            + _ARTIST_WEIGHT * artist_score
            + _VERSION_WEIGHT * version_score,
            6,
        ),
        "reasons": [
            f"title {title_score:.2f}",
            f"artist {artist_score:.2f}",
            f"version {version_score:.2f}",
        ],
    }


def rank(
    line: dict[str, Any],
    items: list[dict[str, Any]],
    match_threshold: float,
    margin: float,
    floor: float,
) -> dict[str, Any]:
    """The ranked candidates and the status of one song line.

    A line is ``matched`` only when one candidate reaches the match
    threshold and leads the next by the margin; two candidates inside the
    margin make it ``ambiguous`` and nothing picks one; none above the
    floor make it ``missing``.
    """
    scored = sorted(
        (score_line(line, item) for item in items),
        key=lambda candidate: (-candidate["score"], candidate["item_id"]),
    )
    considered = [candidate for candidate in scored if candidate["score"] >= floor]
    if not considered:
        status = "missing"
    elif considered[0]["score"] >= match_threshold:
        lead = (
            considered[0]["score"] - considered[1]["score"]
            if len(considered) > 1
            else 1.0
        )
        status = "matched" if lead >= margin else "ambiguous"
    else:
        status = "missing"
    return {"status": status, "candidates": considered}

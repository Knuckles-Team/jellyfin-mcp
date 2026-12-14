"""The shared media-item link key the library read carries (SCION-SOURCE-INGEST-R926.15).

The ``media-library-link`` contract keys a media item by the SHA-256 of
``kind|title|year``. This module only assembles that raw string from an item the
library read returns; the contract's own normalizer folds the title and mints the
key, so no key rule is repeated here.
"""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any

#: The item field the declared ``jellyfin-library`` edge reads the key from.
LINK_KEY_FIELD = "MediaLinkKey"

#: Item types that share the kind of the same work held in another library.
_KIND_BY_TYPE = {"audiobook": "book"}


def media_link_key(item: MutableMapping[str, Any]) -> str | None:
    """``kind|title|year`` for an item that names a type, a title and a year, else ``None``."""
    kind = str(item.get("Type") or "").strip().lower()
    title = str(item.get("Name") or "").strip()
    year = item.get("ProductionYear")
    if not kind or not title or year is None or not str(year).strip():
        return None
    return f"{_KIND_BY_TYPE.get(kind, kind)}|{title}|{str(year).strip()}"


def with_media_link_keys(result: Any) -> Any:
    """``result`` with the link key set on every item of its ``Items`` list that has one."""
    items = result.get("Items") if isinstance(result, dict) else None
    for item in items if isinstance(items, list) else ():
        if isinstance(item, dict):
            key = media_link_key(item)
            if key is not None:
                item[LINK_KEY_FIELD] = key
    return result

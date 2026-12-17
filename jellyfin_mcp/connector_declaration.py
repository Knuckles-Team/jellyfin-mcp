"""What Jellyfin provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    title="Jellyfin",
    dashboard=DashboardCard(
        widget_type="jellyfin",
        name="Jellyfin",
        category="Media",
        icon="film",
        env_prefix="JELLYFIN",
    ),
)

# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.media.jellyfin-mcp — jellyfin-mcp

Owner: jellyfin-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `jellyfin-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `jellyfin-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002` (stop declaring :author in the shared namespace) is exercised, **Then** stop declaring :Author in the shared namespace.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### Edge Cases

- If `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002` is not met, its proving test fails: stop declaring :author in the shared namespace.
- If `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.

## Requirements

- **FR-001**: Stop declaring :Author in the shared namespace. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002`.
- **FR-002**: Default content. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001`.
- **FR-003**: Live TV manager agent. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005`.
- **FR-004**: Media librarian agent. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006`.
- **FR-005**: Jellyfin operator agent. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007`.
- **FR-006**: Playback coordinator agent. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008`.
- **FR-007**: Server administrator agent. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009`.

## Success Criteria

- **SC-001**: Stop declaring :Author in the shared namespace. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002`.
- **SC-002**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001`.
- **SC-003**: The prompt `jellyfin-live-tv-manager` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005`.
- **SC-004**: The prompt `jellyfin-media-librarian` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006`.
- **SC-005**: The prompt `jellyfin-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007`.
- **SC-006**: The prompt `jellyfin-playback-coordinator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008`.
- **SC-007**: The prompt `jellyfin-server-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-006 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-007 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The jellyfin-mcp connector's served record classes join with the classes other fleet connectors serve through the identities below. Each competency question joins a class this connector serves with a declared core class the fleet's queries read.

### CQ-1 Which served asset occurrence records reference a memory through the attachedToMessage link?

- Join keys: the served asset occurrence identity and the memory it references through attachedToMessage.
- OWL: core:AssetOccurrence :attachedToMessage core:Memory.
- SHACL: every served asset occurrence that follows attachedToMessage resolves to a declared core:Memory.
- UQL: SELECT ?d ?c WHERE { ?d a core:AssetOccurrence ; jellyfin:attachedToMessage ?c . ?c a core:Memory }.

### CQ-2 Which served media item records reference a media collection through the belongsToCollection link?

- Join keys: the served media item identity and the media collection it references through belongsToCollection.
- OWL: core:MediaItem :belongsToCollection core:MediaCollection.
- SHACL: every served media item that follows belongsToCollection resolves to a declared core:MediaCollection.
- UQL: SELECT ?d ?c WHERE { ?d a core:MediaItem ; jellyfin:belongsToCollection ?c . ?c a core:MediaCollection }.

### CQ-3 Which served asset occurrence records reference a system through the downloadedVia link?

- Join keys: the served asset occurrence identity and the system it references through downloadedVia.
- OWL: core:AssetOccurrence :downloadedVia core:System.
- SHACL: every served asset occurrence that follows downloadedVia resolves to a declared core:System.
- UQL: SELECT ?d ?c WHERE { ?d a core:AssetOccurrence ; jellyfin:downloadedVia ?c . ?c a core:System }.

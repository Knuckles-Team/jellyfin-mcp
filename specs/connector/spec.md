# CONN-JELLYFIN-MCP — Jellyfin server authentication

Part: conn.media.jellyfin-mcp — jellyfin-mcp

Owner: jellyfin-mcp. Cross-repo IDs: none.

## Purpose and user stories

An agent must call the Jellyfin server API through this connector. The server must accept the configured API key on every request.

## Why a new spec

The `specs/` tree held only the template and the index.
No local spec owned this behavior, so this spec is the first capability spec.

## Scope and interfaces

The connector owns its Jellyfin operations, their mappings and their MCP tool annotations.
The connector SDK owns tool registration, transport and the shared client contracts.
Code: ../../jellyfin_mcp/api/api_client_base.py ../../scripts/generate_code.py ../../tests/test_auth_header.py

## Open questions

- None.

## User Scenarios & Testing

### User Story 1 - Jellyfin server authentication (Priority: P1)

An agent must call the Jellyfin server API through this connector. The server must accept the configured API key on every request.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R002` (env declarations match the code) is exercised, **Then** `tests/test_env_declarations.py::test_env_declarations_match_the_code_read_surface` must pass.

2. **Given** an API key is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R001` (MediaBrowser token header) is exercised, **Then** `tests/test_auth_header.py::test_token_sent_as_mediabrowser_authorization_header` must pass.

### User Story 2 - Accounts and playlists for an agent (Priority: P2)

An operator onboards a person to the media server with the least privilege and builds an ordered playlist from a list of songs. The agent needs composite tools that are idempotent, explained and safe to repeat.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R003.1` (composite tools are typed and declared) is exercised, **Then** `tests/test_composite_tools.py::test_composites_are_declared_and_none_is_a_router` must pass.

2. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R008` (a user is ensured with least privilege) is exercised, **Then** `tests/test_user_provisioning.py::test_ensure_user_is_idempotent_least_privilege_and_credential_free` must pass.

3. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R009` (a user is found by name or link) is exercised, **Then** `tests/test_user_provisioning.py::test_find_user_by_name_and_by_link_and_refuses_email` must pass.

4. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R010` (single sign-on links are managed and the secret never leaves) is exercised, **Then** `tests/test_sso_links.py::test_links_are_idempotent_and_the_secret_never_leaves` must pass.

5. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R011` (a wanted song list is matched against the library) is exercised, **Then** `tests/test_song_match.py::test_matches_are_deterministic_and_near_ties_are_ambiguous` must pass.

6. **Given** the connector is configured, **When** the behaviour of row `CONN-JELLYFIN-MCP-R012` (an ordered playlist is reconciled) is exercised, **Then** `tests/test_playlist_reconcile.py::test_reconcile_is_idempotent_ordered_and_refuses_non_audio` must pass.

### Edge Cases

- If `CONN-JELLYFIN-MCP-R002` is not met, its proving test fails: env declarations match the code.

## Requirements

- **FR-001**: Env declarations match the code. Rows: `CONN-JELLYFIN-MCP-R002`.
- **FR-002**: The API key is sent as the MediaBrowser Authorization header. Rows: `CONN-JELLYFIN-MCP-R001`.
- **FR-005**: The whole surface is declared. Rows: `CONN-JELLYFIN-MCP-R005`.

- **FR-010**: Composite tools are typed and declared. Rows: `CONN-JELLYFIN-MCP-R003.1`.
- **FR-011**: A user is ensured with least privilege. Rows: `CONN-JELLYFIN-MCP-R008`.
- **FR-012**: A user is found by name or link. Rows: `CONN-JELLYFIN-MCP-R009`.
- **FR-013**: Single sign-on links are managed and the secret never leaves. Rows: `CONN-JELLYFIN-MCP-R010`.
- **FR-014**: A wanted song list is matched against the library. Rows: `CONN-JELLYFIN-MCP-R011`.
- **FR-015**: An ordered playlist is reconciled. Rows: `CONN-JELLYFIN-MCP-R012`.

## Success Criteria

- **SC-001**: `tests/test_env_declarations.py::test_env_declarations_match_the_code_read_surface` must pass. Rows: `CONN-JELLYFIN-MCP-R002`.
- **SC-002**: `tests/test_auth_header.py::test_token_sent_as_mediabrowser_authorization_header` must pass. Rows: `CONN-JELLYFIN-MCP-R001`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-JELLYFIN-MCP-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-JELLYFIN-MCP-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-JELLYFIN-MCP-R005` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-010 | `CONN-JELLYFIN-MCP-R003.1` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
| FR-011 | `CONN-JELLYFIN-MCP-R008` | [plan.md](plan.md) | T-008 | [test-spec.md](test-spec.md) |
| FR-012 | `CONN-JELLYFIN-MCP-R009` | [plan.md](plan.md) | T-009 | [test-spec.md](test-spec.md) |
| FR-013 | `CONN-JELLYFIN-MCP-R010` | [plan.md](plan.md) | T-010 | [test-spec.md](test-spec.md) |
| FR-014 | `CONN-JELLYFIN-MCP-R011` | [plan.md](plan.md) | T-011 | [test-spec.md](test-spec.md) |
| FR-015 | `CONN-JELLYFIN-MCP-R012` | [plan.md](plan.md) | T-012 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

The media item classes join with the classes other fleet connectors serve through the shared media key of the media-library-link contract. Each competency question joins this connector's classes with the classes served by at least two other fleet connectors.

### CQ-1 Which library items were also fetched by a download or captured by a recording?

- Join keys: the media key: the SHA-256 of the kind, the folded title and the year
- OWL: MediaItem hasLinkKey LinkKey; hasLinkKey is a sub-property of core:sameMediaItem
- SHACL: every item with a type, a title and a four-digit year has exactly one media key
- UQL: SELECT ?a ?b WHERE { ?a a core:MediaItem ; core:sameMediaItem ?b . ?b a core:MediaItem }

The join properties the ontology declares for this question:

- `:hasLinkKey` joins `:MediaItem` onto the key class `:LinkKey`, a subclass of the declared core class `core:Concept`.

### CQ-2 Which books in the library also exist in an audiobook library or a file store?

- Join keys: the media key of the book kind, the folded title and the year
- OWL: MediaItem hasLinkKey LinkKey; two items on the same key are core:sameMediaItem
- SHACL: a book item names its title and its year before it takes a key
- UQL: SELECT ?book ?other WHERE { ?book a core:MediaItem ; core:sameMediaItem ?other . ?other a core:Book }

The join properties the ontology declares for this question:

- `:hasLinkKey` joins `:MediaItem` onto the key class `:LinkKey`, a subclass of the declared core class `core:Concept`.

### CQ-3 Which photo or video libraries hold the same work the media library serves?

- Join keys: the media key shared by every connector that serves the item
- OWL: MediaItem hasLinkKey LinkKey; the derived core:sameMediaItem is symmetric
- SHACL: a refused key leaves the item and its other edges in the batch
- UQL: SELECT ?m ?x WHERE { ?m a core:MediaItem ; core:sameMediaItem ?x . FILTER(?m != ?x) }

The join properties the ontology declares for this question:

- `:hasLinkKey` joins `:MediaItem` onto the key class `:LinkKey`, a subclass of the declared core class `core:Concept`.

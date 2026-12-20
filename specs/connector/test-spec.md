# CONN-JELLYFIN-MCP — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Level | Setup and input | Expected observation | Evidence |
|---|---|---|---|---|---|
| T-001 | CONN-JELLYFIN-MCP-R001 | Unit | Patched session GET, token `abc123` | The session header `Authorization` equals `MediaBrowser Token="abc123"`. No `X-Emby-Token` header exists. | `tests/test_auth_header.py` |
| T-002 | CONN-JELLYFIN-MCP-R002 | Unit | Repository env declarations | The SDK env-drift check exits 0 with no dead or undocumented variable. | `tests/test_env_declarations.py` |

## Negative and boundary cases

The test asserts that the rejected header is absent.

## Quality and release proof

Run `pytest -q tests/test_auth_header.py`. The served proof is the fleet acceptance check through the gateway.
| T-003 | CONN-JELLYFIN-MCP-R003 | Unit | Tool surface | The ingest registrar serves only typed tools; no action or params_json parameter and no condensed tool exists. | `tests/test_coverage_gap_fillers.py` |
| T-004 | CONN-JELLYFIN-MCP-R004 | Unit | Item read | `get_item` without a user id requests `/Items` with the `ids` filter; with a user id it requests the user-scoped route. | `tests/test_coverage_gap_fillers.py` |
| T-005 | CONN-JELLYFIN-MCP-R005 | Unit | Surface | Every served tool is called by a contract step. | `tests/test_surface_contracts.py` |
| T-006 | CONN-JELLYFIN-MCP-R003.1 | Unit | Surface | Every served composite is declared in the contract and none takes an action or params_json argument. | `tests/test_composite_tools.py` |
| T-008 | CONN-JELLYFIN-MCP-R008 | Unit | Recorded server, absent then present user | Created once, policy non-admin with named libraries, a second call changes nothing, no credential in output. | `tests/test_user_provisioning.py` |
| T-009 | CONN-JELLYFIN-MCP-R009 | Unit | Recorded users | Name and link lookups return one user; email-only is refused. | `tests/test_user_provisioning.py` |
| T-010 | CONN-JELLYFIN-MCP-R010 | Unit | Recorded plugin config | Link add and remove are idempotent, other fields unchanged, secret absent from output and audit. | `tests/test_sso_links.py` |
| T-011 | CONN-JELLYFIN-MCP-R011 | Unit | Recorded audio library | Statuses and ranked candidates are stable; a near tie is ambiguous. | `tests/test_song_match.py` |
| T-012 | CONN-JELLYFIN-MCP-R012 | Unit | Recorded playlist | Order, positions and no-op repeat hold; a non-audio id is refused. | `tests/test_playlist_reconcile.py` |

## Row test entries

- `CONN-JELLYFIN-MCP-R006`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved 0.17.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-JELLYFIN-MCP-R007`: `tests/test_media_link_emission.py::test_an_item_carries_the_key_the_contract_mints` — syncs recorded items through the SDK source sync and asserts the edge, the shared key node, the case and punctuation folding, and the per-edge refusal of an unusable year.
- `CONN-JELLYFIN-MCP-R013`: `tests/test_closed_read_views.py::test_destructive_config_reads_return_the_real_upstream_content` — calls each destructive config read against a recorded server and asserts the real nested upstream content, including a secret-named field minted at run time, is present in the served tool output; `tests/test_tool_effects.py::test_every_touched_tool_serves_its_declared_effect` enumerates the five destructive reads and their explicit `@destructive_operation` declarations.

## Row test entries (onboarding and playlist use cases)

- `CONN-JELLYFIN-MCP-R003.1`: `tests/test_composite_tools.py::test_composites_are_declared_and_none_is_a_router` — recorded-server fixtures prove the outcome and each typed refusal of the row.
- `CONN-JELLYFIN-MCP-R008`: `tests/test_user_provisioning.py::test_ensure_user_is_idempotent_least_privilege_and_credential_free` — recorded-server fixtures prove the outcome and each typed refusal of the row.
- `CONN-JELLYFIN-MCP-R009`: `tests/test_user_provisioning.py::test_find_user_by_name_and_by_link_and_refuses_email` — recorded-server fixtures prove the outcome and each typed refusal of the row.
- `CONN-JELLYFIN-MCP-R010`: `tests/test_sso_links.py::test_links_are_idempotent_and_the_secret_never_leaves` — recorded-server fixtures prove the outcome and each typed refusal of the row.
- `CONN-JELLYFIN-MCP-R011`: `tests/test_song_match.py::test_matches_are_deterministic_and_near_ties_are_ambiguous` — recorded-server fixtures prove the outcome and each typed refusal of the row.
- `CONN-JELLYFIN-MCP-R012`: `tests/test_playlist_reconcile.py::test_reconcile_is_idempotent_ordered_and_refuses_non_audio` — recorded-server fixtures prove the outcome and each typed refusal of the row.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-JELLYFIN-MCP-R006` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-JELLYFIN-MCP-R006` (the bound test fails when a pin leaves the 0.17 line or the lock resolves another line) |
| `CONN-JELLYFIN-MCP-R007` | n/a: the row reads one item of the library reply | n/a: the contract registry ships in the SDK | n/a: a sync reads each record once and keeps no shared state | `CONN-JELLYFIN-MCP-R007` (a refused key leaves the record and its other edges in the batch) | n/a: the key is a pure function of the item, so a replay mints the same node | n/a: the edge adds one normalizer call per item | n/a: the row holds no credential | n/a: the key field is additive and the edge is removed with the declaration |

|  `CONN-JELLYFIN-MCP-R003.1` | `CONN-JELLYFIN-MCP-R003.1` (an undeclared composite) | n/a: the contract ships in this package | n/a: the surface loads once | n/a: it loads whole or not at all | n/a: a pure read | n/a: no I/O | n/a: the row holds no credential | n/a: the tuple is additive  |
|  `CONN-JELLYFIN-MCP-R008` | `CONN-JELLYFIN-MCP-R008` (a bad name or library is refused before any write) | `CONN-JELLYFIN-MCP-R008` (the server must be reachable, else the call fails before a write) | `CONN-JELLYFIN-MCP-R008` (two ensures of one name converge: the create is read-then-write and a conflict re-reads) | `CONN-JELLYFIN-MCP-R008` (a created user whose policy write fails is reported and the next call completes it) | `CONN-JELLYFIN-MCP-R008` (a repeat call changes nothing) | `CONN-JELLYFIN-MCP-R008` (one user and one policy write per call) | `CONN-JELLYFIN-MCP-R008` (needs the server API key; administrators are never created or lowered) | `CONN-JELLYFIN-MCP-R008` (additive; the user stays and a later call disables or enables it ) |
|  `CONN-JELLYFIN-MCP-R009` | `CONN-JELLYFIN-MCP-R009` (an email-only lookup is refused) | `CONN-JELLYFIN-MCP-R009` (the link read is skipped when the plugin is absent) | n/a: a pure read | n/a: a pure read | n/a: a pure read | `CONN-JELLYFIN-MCP-R009` (one users list read) | `CONN-JELLYFIN-MCP-R009` (needs the server API key) | n/a: additive read  |
|  `CONN-JELLYFIN-MCP-R010` | `CONN-JELLYFIN-MCP-R010` (an unknown provider or user is refused) | `CONN-JELLYFIN-MCP-R010` (the plugin must be installed, else SSO_PLUGIN_ABSENT) | `CONN-JELLYFIN-MCP-R010` (a write re-reads the config and refuses a link that conflicts) | `CONN-JELLYFIN-MCP-R010` (the write is one whole-config put, so it applies whole or not at all) | `CONN-JELLYFIN-MCP-R010` (linking twice leaves one link) | `CONN-JELLYFIN-MCP-R010` (one config read and one put per call) | `CONN-JELLYFIN-MCP-R010` (needs the server API key; the secret never leaves the connector) | `CONN-JELLYFIN-MCP-R010` (unlink restores the previous map ) |
|  `CONN-JELLYFIN-MCP-R011` | `CONN-JELLYFIN-MCP-R011` (an empty list or a line without a title is refused) | `CONN-JELLYFIN-MCP-R011` (the library read must succeed or the call fails whole) | n/a: a pure read | n/a: a pure read | n/a: the same input gives the same output | `CONN-JELLYFIN-MCP-R011` (one search per distinct artist) | `CONN-JELLYFIN-MCP-R011` (needs the server API key; read only) | n/a: additive read  |
|  `CONN-JELLYFIN-MCP-R012` | `CONN-JELLYFIN-MCP-R012` (a non-audio or unknown id is refused before any write) | `CONN-JELLYFIN-MCP-R012` (the server must be reachable, else the call fails before a write) | `CONN-JELLYFIN-MCP-R012` (a second reconcile reads the live order and moves only what differs) | `CONN-JELLYFIN-MCP-R012` (a failure after some adds leaves a valid partial playlist the next call completes) | `CONN-JELLYFIN-MCP-R012` (a repeat call changes nothing) | `CONN-JELLYFIN-MCP-R012` (one add call per batch and one move per displaced item) | `CONN-JELLYFIN-MCP-R012` (needs the server API key; no item is deleted from the library) | `CONN-JELLYFIN-MCP-R012` (additive; remove_others is off by default ) |
| `CONN-JELLYFIN-MCP-R013` | n/a: the server answers the named section or plugin or refuses itself | `CONN-JELLYFIN-MCP-R013` (the server must answer, else the call fails) | n/a: a read changes nothing | n/a: a read has no partial write | n/a: a repeat read answers again | n/a: one request per call | `CONN-JELLYFIN-MCP-R013` (the destructive reads need the server API key and the owner approval; the real content reaches only an approved caller) | n/a: a read changes no state |

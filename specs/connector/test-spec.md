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

## Row test entries

- `CONN-JELLYFIN-MCP-R006`: `tests/test_scion_0_17.py::test_the_scion_sdk_0_17_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.17.1,<0.18, reads uv.lock for a resolved 0.17.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-JELLYFIN-MCP-R007`: `tests/test_media_link_emission.py::test_an_item_carries_the_key_the_contract_mints` — syncs recorded items through the SDK source sync and asserts the edge, the shared key node, the case and punctuation folding, and the per-edge refusal of an unusable year.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-JELLYFIN-MCP-R006` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-JELLYFIN-MCP-R006` (the bound test fails when a pin leaves the 0.17 line or the lock resolves another line) |
| `CONN-JELLYFIN-MCP-R007` | n/a: the row reads one item of the library reply | n/a: the contract registry ships in the SDK | n/a: a sync reads each record once and keeps no shared state | `CONN-JELLYFIN-MCP-R007` (a refused key leaves the record and its other edges in the batch) | n/a: the key is a pure function of the item, so a replay mints the same node | n/a: the edge adds one normalizer call per item | n/a: the row holds no credential | n/a: the key field is additive and the edge is removed with the declaration |

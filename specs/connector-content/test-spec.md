# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `tests/test_agent_rows.py` | The prompt `jellyfin-live-tv-manager` has exactly one row and the row names only tools the prompt holds. |
| T-003 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` | `tests/test_agent_rows.py` | The prompt `jellyfin-media-librarian` has exactly one row and the row names only tools the prompt holds. |
| T-004 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `jellyfin-operator` has exactly one row and the row names only tools the prompt holds. |
| T-005 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008` | `tests/test_agent_rows.py` | The prompt `jellyfin-playback-coordinator` has exactly one row and the row names only tools the prompt holds. |
| T-006 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009` | `tests/test_agent_rows.py` | The prompt `jellyfin-server-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R010` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Rows awaiting bound tests
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002`: planned proof `tests/test_ontology_namespace.py::test_no_duplicate_class_iri_with_core`. Expected: Loading the media ontology with core yields no class IRI declared twice, and Book authors use mv:contributor to :Person.. Refusal: Re-adding a :Author class in the shared namespace makes the duplicate-IRI check fail.. Also `tests/test_ontology_one_schema.py::test_pack_declares_no_core_owned_term`.

## Row test entries

- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1`: `tests/test_runtime_coverage.py::test_jellyfin_universe_is_covered` (planned; the verification change adds the test): every operation of the pinned universe fixture maps to exactly one served tool, and the test fails while listing any uncovered operation.
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R010`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.



## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` | n/a: the test validates the pinned universe fixture before it maps anything | n/a: the test input is the pinned universe fixture; a missing fixture refuses the verification before any claim is made | n/a: the verification is a single test pass over a static registry; no runtime state | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (a partially mapped surface fails the test; coverage is all-or-nothing) | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (the mapping is deterministic: same fixture and registry, same result) | n/a: no runtime limit; the fixture is bounded by the pinned universe | n/a: the tool surface is the boundary; the verification reads the registry, not the server | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (a new upstream version re-extracts the fixture and re-proves the row) |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R015` | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R015` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R015` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |

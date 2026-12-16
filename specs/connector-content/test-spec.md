# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` |
| T-003 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `tests/test_repo_video_source.py::test_the_video_source_stays_inside_the_sentence_ceiling` |
| T-004 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `tests/test_repo_video_source.py::test_the_video_source_names_its_grounding` |
| T-005 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `tests/test_repo_video_source.py::test_the_video_source_holds_no_private_content` |
| T-006 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` | `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` |
| T-007 | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` | `tests/test_repo_video_source.py::test_the_readme_links_the_video_by_release_asset_url` |

## Rows awaiting bound tests
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002`: planned proof `tests/test_ontology_namespace.py::test_no_duplicate_class_iri_with_core`. Expected: Loading the media ontology with core yields no class IRI declared twice, and Book authors use mv:contributor to :Person.. Refusal: Re-adding a :Author class in the shared namespace makes the duplicate-IRI check fail.. Also `tests/test_ontology_one_schema.py::test_pack_declares_no_core_owned_term`.

## Row test entries

- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005`: `tests/test_repo_video_source.py::test_the_video_source_shape_is_valid` (with the ceiling, grounding and privacy tests beside it): the committed source validates against its shape, stays inside the sentence ceiling, names the document each sentence echoes, and holds no private content.
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006`: `tests/test_repo_video_source.py::test_the_scene_content_digest_matches_the_sources` (with the release-asset embed test beside it): the recorded scene content digest matches the committed scene sources, and the README links the video by release asset URL.

- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1`: `tests/test_runtime_coverage.py::test_jellyfin_universe_is_covered` (planned; the verification change adds the test): every operation of the pinned universe fixture maps to exactly one served tool, and the test fails while listing any uncovered operation.
- `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.



## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` | n/a: the test validates the pinned universe fixture before it maps anything | n/a: the test input is the pinned universe fixture; a missing fixture refuses the verification before any claim is made | n/a: the verification is a single test pass over a static registry; no runtime state | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (a partially mapped surface fails the test; coverage is all-or-nothing) | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (the mapping is deterministic: same fixture and registry, same result) | n/a: no runtime limit; the fixture is bounded by the pinned universe | n/a: the tool surface is the boundary; the verification reads the registry, not the server | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1` (a new upstream version re-extracts the fixture and re-proves the row) |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005` (an empty sentence or a broken palette color refuses, named by the bound test) | n/a: the bound test reads no external service | n/a: one test process reads the files | n/a: validation refuses before any upload | n/a: the suite reruns identically | n/a: the suite bounds the run | n/a: the test reads the checkout only | n/a: no state persists between releases |
| `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` | `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006` (a stale digest refuses before any upload) | n/a: the README holds a plain release URL | n/a: one release cuts per version | n/a: a missing asset fails the release procedure | n/a: cutting the release is idempotent | n/a: the release procedure bounds the run | n/a: only the owner cuts a release | n/a: a removed release fails the embed check |

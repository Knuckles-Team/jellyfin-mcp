# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002 Stop declaring :Author in the shared namespace.
- [x] T002 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001 Default content.
- [ ] T003 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1 Add the runtime coverage verification: `tests/test_runtime_coverage.py` loads the pinned Jellyfin API universe fixture and the served tool registry and asserts that every universe operation maps to exactly one served tool; bound test `tests/test_runtime_coverage.py::test_jellyfin_universe_is_covered` (planned).
- [ ] T004 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R004 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T005 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005 Live TV manager agent.
- [ ] T006 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006 Media librarian agent.
- [ ] T007 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007 Jellyfin operator agent.
- [ ] T008 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008 Playback coordinator agent.
- [ ] T009 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009 Server administrator agent.
- [ ] T010 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R010 The connector declares what it provides to the core.
- [ ] T011 [US1] CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R015 Every hand-written tool states its effect: read, write or destructive.

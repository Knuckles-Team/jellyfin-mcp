# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — Quickstart

Governing spec: [spec.md](spec.md).

## Scenario: the served surface covers the Jellyfin API universe

Rows: `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003` to
`CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R003.1`.

```bash
uv run pytest tests/test_runtime_coverage.py
```

Expected: every test passes (planned: the verification change adds
`tests/test_runtime_coverage.py`; the scenario is red until then).
Every operation of the pinned universe fixture is reachable through
exactly one served tool, and the test lists any uncovered operation.

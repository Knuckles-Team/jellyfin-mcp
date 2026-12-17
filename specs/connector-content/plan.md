# CONN-JELLYFIN-MCP-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `jellyfin-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `jellyfin_mcp` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 2 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
jellyfin_mcp/__init__.py  existing
jellyfin_mcp/ontology/media.ttl  existing
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R002`: the `jellyfin_mcp:connector` entry point (`jellyfin_mcp/__init__.py` line 12) -> SDK loads the packaged ontology `jellyfin_mcp/ontology/media.ttl`, which declares `:Author` at line 14 and uses it as the range at line 211.
2. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R001`: the `jellyfin-mcp = scion_sdk.cli:serve` console script in `pyproject.toml` -> entry point `jellyfin_mcp:connector` (`jellyfin_mcp/__init__.py` line 12) -> SDK-built server serving the packaged `jellyfin_mcp/skills` and `jellyfin_mcp/ontology` content.
3. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R005`: MCP `prompts/list` -> `jellyfin_mcp/prompts/jellyfin-live-tv-manager.json` served by the SDK from the package.
4. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R006`: MCP `prompts/list` -> `jellyfin_mcp/prompts/jellyfin-media-librarian.json` served by the SDK from the package.
5. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R007`: MCP `prompts/list` -> `jellyfin_mcp/prompts/jellyfin-operator.json` served by the SDK from the package.
6. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R008`: MCP `prompts/list` -> `jellyfin_mcp/prompts/jellyfin-playback-coordinator.json` served by the SDK from the package.
7. `CONN-JELLYFIN-MCP-CONNECTOR-CONTENT-R009`: MCP `prompts/list` -> `jellyfin_mcp/prompts/jellyfin-server-administrator.json` served by the SDK from the package.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.

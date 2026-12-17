# Configuration, trust, and privacy

This page is the operator contract for `jellyfin-mcp`. Package-specific endpoint,
authentication, tool-toggle, and model settings remain documented in the
repository README and the installed command's `--help` output. Runtime values
must be injected by the launcher; they do not belong in source, packaged skill
content, traces, or generated reports.

## Capability configuration

The current capability surface is defined by three versioned artifacts:

- the action-routed MCP tools described in the README and `docs/usage.md`;
- the compact canonical skill plus any specialist `WORKFLOW.md` procedures;
- `connector_manifest.yml` and its ontology, mappings, shapes, fixtures,
  migrations, tool-schema fingerprints, and certification metadata.

Treat those artifacts as a unit during release and deployment. Do not enable a
skill whose certification or tool-schema fingerprint does not match the
installed package. Use the compact/intent-oriented tool surface for delegated
agents; expose verbose per-operation tools only for compatibility or debugging.

## Authentication modes

The connector signs in to Jellyfin in one of three ways, tried in this order:

1. **OIDC token delegation (RFC 8693).** With `ENABLE_DELEGATION=true`, the token of
   the calling MCP client is exchanged at `OIDC_TOKEN_ENDPOINT` for a Jellyfin access
   token, using `OIDC_CLIENT_ID` and `OIDC_CLIENT_SECRET`, the requested
   `JELLYFIN_AUDIENCE` and `DELEGATED_SCOPES` (default `api`). The calls then run as
   the caller. If any of the endpoint, client id or client secret is missing, the
   request fails with a configuration error rather than falling back. When the call
   carries no client token, delegation does not apply and the next mode is used.
2. **API key.** `JELLYFIN_API_KEY`.
3. **Username and password.** `JELLYFIN_USERNAME` and `JELLYFIN_PASSWORD`.

`JELLYFIN_URL` is always required. Rejected credentials surface as an authentication
error that asks you to check the configured credential and endpoint references; the
secret values are never logged. The full variable list with defaults is in
[Deployment](deployment.md#configuration-environment).

## Tool visibility

Limit the tools a client sees to keep the model context small. The server policy
comes from the command line or the environment:

- `--tools` / `--toolsets` and `--disabled-tools` / `--disabled-toolsets` on startup,
  or `MCP_ENABLED_TOOLS` / `MCP_DISABLED_TOOLS`.
- `MCP_ENABLED_TAGS` / `MCP_DISABLED_TAGS` to select by tag.

On HTTP transports a client may narrow that policy, never widen it, with query
parameters (`?tools=tool1,tool2`, `?tags=tag1`) or the headers
`x-mcp-enabled-tools`, `x-mcp-disabled-tools`, `x-mcp-enabled-tags` and
`x-mcp-disabled-tags`. A malformed filter exposes nothing. These settings are
implemented by the shared Scion SDK.

## Tool authorization with Eunomia

`EUNOMIA_TYPE` selects policy-driven tool authorization: `none` (default),
`embedded` (policies read from `EUNOMIA_POLICY_FILE`, default `mcp_policies.json`)
or `remote` (policies served from `EUNOMIA_REMOTE_URL`).

## Runtime values and secrets

- Supply service endpoints, tenant identifiers, credentials, and model keys
  through environment variables or a mounted secret provider.
- Use non-personal agent aliases and opaque tenant/correlation identifiers.
- Keep developer directories, workstation names, and deployment hostnames out
  of checked-in configuration.
- Bind network transports to an explicitly chosen interface and require the
  deployment's MCP authentication policy before accepting remote traffic.
- Enable optional agent, embedding, evolution, or observability features only
  when their dependencies and backends are configured and healthy.

The checked-in examples use `localhost` for loopback-only development and
`example.invalid` for replaceable network endpoints. Neither value is a
production default.

## TLS trust

Certificate verification is required. For a private certificate authority,
mount a PEM bundle containing the required intermediate and root certificates,
then configure the client environment with `SSL_CERT_FILE` and, for
Requests-compatible clients, `REQUESTS_CA_BUNDLE`. When `uvx` must use the
native platform trust store while resolving packages, set `UV_NATIVE_TLS=true`.

Do not disable verification to work around an incomplete server chain. Keep CA
bundle locations environment-configured and stable for the runtime; never embed
a workstation path or certificate material in MCP configuration.

## Privacy and data governance

The default observability posture is metadata-only. Do not persist prompts,
message bodies, tool inputs/results, document content, raw traces, credentials,
local paths, hostnames, or personal identity unless an approved data contract
explicitly requires it. Keep Langfuse or OTLP content capture disabled unless a
reviewed retention and access policy authorizes it.

When connector ingestion is enabled, each change must carry tenant, ACL,
classification, retention, provenance, and checkpoint/delta metadata. Reject or
quarantine records that cannot satisfy that contract; never silently widen a
tenant scope. Logs and reports should contain counts, status, and opaque
references only.

## Deployment verification

1. Validate the capability bundle and skill metadata against the installed tool
   schemas.
2. Confirm required secrets are present without printing their values.
3. Check the complete TLS chain with certificate verification enabled.
4. Exercise health/readiness and one least-privilege read operation.
5. Confirm traces arrive under the expected opaque tenant/run identifiers and
   contain no captured content.
6. Record only sanitized pass/fail evidence and version identifiers.

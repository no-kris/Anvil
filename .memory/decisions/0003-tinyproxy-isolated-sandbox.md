# ADR-0003: Tinyproxy Default-Deny Network Sandbox for Agent CLIs

- **Status**: Accepted
- **Date**: 2026-12-22

## Context
Autonomous coding agents run shell commands and network tools. Relying solely on
prompt instructions or `HTTP_PROXY` environment variables does not stop a process
from reaching arbitrary internet endpoints.

## Decision
Run `agent-sandbox` as a non-root container attached **only** to Docker's
`internal-net` (`internal: true`, no default internet gateway). Only
`egress-proxy` (Tinyproxy) bridges `internal-net` and `egress-net`, enforcing
`FilterDefaultDeny Yes`, `ConnectPort 443`, and regex entries in
`docker/tinyproxy/allowlist.txt`. The container defaults to Antigravity CLI
(`AGENT_CLI=antigravity`) and supports switching CLIs via build arg.

## Consequences
- **Benefits**: Network-layer egress enforcement that cannot be bypassed by
  unsetting proxy env vars; portable across Antigravity, Claude Code, and Codex.
- **Trade-offs**: Any new external API or package registry must be explicitly
  added to `docker/tinyproxy/allowlist.txt`.

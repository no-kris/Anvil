# Secure Docker Sandbox & Tinyproxy Egress Control

This template isolates your agentic CLI inside a hardened, non-root Docker
container (`agent-sandbox`) that has **no direct internet route**. It defaults
to **Antigravity CLI (`agy`)** and lets you switch CLIs with a single build arg.

## How Network Isolation Works

1. `internal-net` is configured with `internal: true` in `docker-compose.yml`.
   `agent-sandbox` and `db` are attached **only** to `internal-net`, so they
   cannot reach public IPs directly—even if a script unsets `HTTP_PROXY` /
   `HTTPS_PROXY`.
2. `egress-proxy` (Tinyproxy) bridges `internal-net` and `egress-net` for
   allowlisted agent egress, while `backend` and `frontend` bind strictly to
   `127.0.0.1:8000` and `127.0.0.1:8080` for local browser access.
3. `docker/tinyproxy/tinyproxy.conf` sets `FilterDefaultDeny Yes` and restricts
   `CONNECT` tunnels to port `443` only, permitting only domains matching
   `docker/tinyproxy/allowlist.txt`.

## Running Antigravity CLI (`agy`) in the Sandbox

```bash
# 1. Start Postgres, FastAPI backend, React frontend, and Tinyproxy
docker compose up -d --build

# 2. Build and launch Antigravity CLI directly inside the sandbox
docker compose --profile agent build agent-sandbox
docker compose --profile agent run --rm agent-sandbox agy

# Or open an interactive bash shell inside the sandbox first
docker compose --profile agent run --rm agent-sandbox bash
```

Login state persists inside isolated Docker volumes (`agent_gemini`,
`agent_claude`, `agent_codex`) so you do not have to re-authenticate every run,
while keeping your host `~/.gemini` directory isolated.

## Switching Agentic CLIs

Pass `AGENT_CLI` via your shell or `.env` (options: `antigravity`, `claude`,
`codex`, `all`, `none`):

```bash
# Example: build with Claude Code instead of Antigravity
AGENT_CLI=claude docker compose --profile agent build agent-sandbox
docker compose --profile agent run --rm -e ANTHROPIC_API_KEY agent-sandbox claude

# Example: include Antigravity + Claude Code + Codex together
AGENT_CLI=all docker compose --profile agent build agent-sandbox
```

Because `NPM_CONFIG_PREFIX=/home/agent/.npm-global` is owned by the non-root
`agent` user, you can also install additional Node-based CLIs without root.

## Verifying Proxy Isolation

Run these inside `agent-sandbox` to confirm egress controls are active:

```bash
# Allowed domain (succeeds via Tinyproxy):
curl -I https://pypi.org

# Blocked domain (returns HTTP 403 Filtered by Tinyproxy):
curl -I https://example.com

# Direct bypass attempt (fails — no route on internal-net):
curl --noproxy '*' -I https://example.com
```

## Hardening Tips

- Edit `docker/tinyproxy/allowlist.txt` to comment out providers you are not
  using, and comment out PyPI/npm once dependencies are cached.
- Never mount `~/.ssh`, `~/.aws`, or `/var/run/docker.sock` into `agent-sandbox`.
- Keep `.env` out of Git; pass real provider keys at runtime only (`-e VAR`).

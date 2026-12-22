---
name: security-review
description: >-
  Fast security, secret hygiene, and API-abuse audit checklist for FastAPI +
  React/TypeScript changes. Use before merging features involving auth, API
  keys, external API calls, or user input.
---

# Security & API Safety Audit

Run through these concrete checks before finalizing sensitive changes:

## 1. Secrets & Credentials
- [ ] No hardcoded API keys, tokens, passwords, or private keys in source or tests.
- [ ] All backend secrets use Pydantic `SecretStr` and load from environment variables.
- [ ] `backend/.env.example` uses obvious `DUMMY_*` placeholders.
- [ ] Logs and error responses never include secret values, `Authorization` headers,
      or raw stack traces in production.

## 2. Outbound API Safety (No Spamming)
- [ ] Outbound requests use `SafeExternalClient` (or equivalent) with explicit
      `httpx.Timeout`.
- [ ] Concurrency limit (`Semaphore`) and rate limit (token bucket) are active.
- [ ] Retries are bounded (`<= 3`), use backoff + jitter, and only retry transient
      errors (`429`, `5xx`, network timeouts)—never `400/401/403/404`.
- [ ] Idempotent reads cache responses with a TTL where suitable.
- [ ] Automated tests mock all external HTTP calls (`httpx.MockTransport`).

## 3. Input Validation & Boundaries
- [ ] Request schemas set `extra="forbid"` and constrain string lengths/numeric bounds.
- [ ] Auth/API-key comparisons use constant-time `hmac.compare_digest`.
- [ ] CORS origins are explicitly configured from `Settings` (no wildcard `*` with
      credentials).
- [ ] Frontend never injects untrusted HTML (`dangerouslySetInnerHTML`) and guards
      against double-submit / infinite `useEffect` fetch loops.

## 4. Automated Verification
Run `python scripts/check.py` to verify Ruff security rules (`S`), secret scan,
type checks, and tests.

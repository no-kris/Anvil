---
name: cost-control
description: >-
  Token-frugal engineering playbook to keep AI usage and context costs as low as
  possible without sacrificing code quality or security. Use on large tasks,
  multi-file refactors, or long sessions.
---

# Low-Cost Agentic Engineering Playbook

Every turn resends conversation history, so keeping context small directly cuts
usage cost and improves accuracy.

## 1. Minimize Context Bloat

- **Read selectively**: Search with grep/ripgrep first; open only matching line
  ranges rather than reading entire files or unrelated directories.
- **Skip generated files**: Never read `api.generated.ts`, lockfiles
  (`package-lock.json`, `uv.lock`), or build outputs unless debugging a specific
  generated symbol.
- **Load one skill at a time**: Only open a `SKILL.md` when you need its runbook.

## 2. Minimize Turn Count

- **Batch independent calls**: Issue parallel file reads, parallel file edits,
  and chained shell commands (`cmd1 && cmd2`) in the same turn.
- **Fix all reported errors before re-running**: Read the full linter/typechecker
  output once, fix every reported issue, then re-verify in one pass.

## 3. Trim Tool Output Noise

- Pytest: `uv run pytest tests/test_x.py -q --tb=short` (never `-vv` unless
  debugging a specific diff).
- Vitest: `npx vitest run path/to/file.test.ts` (never watch mode).
- Linters: `ruff`, `ty`, and `oxlint` emit compact output—let them catch style,
  docstrings, and type bugs at zero LLM cost.

## 4. Model & Subagent Discipline

- Do not launch subagents or swarms for straightforward 1–3 file tasks.
- When delegating read-only codebase research or repetitive mechanical checks,
  pick the lightest capable model (`flash` / `flash_lite`).
- Keep sessions focused on one feature/PR; compact or start a fresh session once
  a milestone is merged.

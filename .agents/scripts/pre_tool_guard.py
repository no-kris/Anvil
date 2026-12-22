"""Deterministic PreToolUse guard hook for Antigravity.

Blocks accidental writes of real API keys/secrets or staging real `.env` files
at zero LLM token cost while explicitly allowing `DUMMY_*` placeholders.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)

ENV_WRITE_ALLOWLIST = {".env.example", ".env.template", ".env.sample"}


def _emit(decision: str, reason: str = "") -> None:
    """Write a protojson-compliant PreToolUse hook decision to stdout.

    Args:
        decision: Hook decision (`allow` or `deny`).
        reason: Optional human-readable explanation when denying a tool call.

    Returns:
        None. Writes JSON directly to stdout.
    """
    payload: dict[str, str] = {"decision": decision}
    if reason:
        payload["reason"] = reason
    sys.stdout.write(json.dumps(payload))


def _extract_written_text(args: dict[str, object]) -> str:
    """Collect candidate text being written or edited by a file tool call.

    Args:
        args: Tool call arguments from `write_file` or `edit_file`.

    Returns:
        Combined string of newly introduced file content.
    """
    parts: list[str] = []
    for key in ("Content", "Replacement"):
        val = args.get(key)
        if isinstance(val, str):
            parts.append(val)
    edits = args.get("Edits")
    if isinstance(edits, list):
        for item in edits:
            if isinstance(item, dict) and isinstance(item.get("Replacement"), str):
                parts.append(str(item["Replacement"]))
    return "\n".join(parts)


def _check_file_write(args: dict[str, object]) -> tuple[str, str]:
    """Inspect file write/edit arguments for `.env` misuse or secret leaks.

    Args:
        args: Tool call arguments containing `Path` and text fields.

    Returns:
        Tuple of `(decision, reason)`.
    """
    raw_path = str(args.get("Path", ""))
    filename = Path(raw_path).name

    if filename == ".env" or (filename.startswith(".env.") and filename not in ENV_WRITE_ALLOWLIST):
        return (
            "deny",
            f"Blocked writing directly to '{filename}'. Use '.env.example' with DUMMY_* keys.",
        )

    if filename == "pre_tool_guard.py":
        return ("allow", "")

    text = _extract_written_text(args)
    for label, pattern in SECRET_PATTERNS:
        match = pattern.search(text)
        if match and "DUMMY_" not in match.group(0) and "EXAMPLE_" not in match.group(0):
            return (
                "deny",
                f"Blocked potential real secret ({label}) in '{filename}'. Use a DUMMY_* placeholder.",
            )

    return ("allow", "")


def _check_command(args: dict[str, object]) -> tuple[str, str]:
    """Inspect shell command arguments for accidental `.env` commits.

    Args:
        args: Tool call arguments containing `CommandLine`.

    Returns:
        Tuple of `(decision, reason)`.
    """
    cmd = str(args.get("CommandLine", ""))
    if re.search(r"\bgit\s+add\b[^\n]*\s\.env(?:\s|$)", cmd):
        return ("deny", "Blocked staging '.env'. Only commit '.env.example'.")
    return ("allow", "")


def main() -> int:
    """Read hook payload from stdin, evaluate safety rules, and emit decision.

    Returns:
        Process exit code (`0` for normal hook evaluation).
    """
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        _emit("allow")
        return 0

    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name", ""))
    args = tool_call.get("args") or {}

    if tool_name in {"write_file", "edit_file"}:
        decision, reason = _check_file_write(args)
    elif tool_name == "run_command":
        decision, reason = _check_command(args)
    else:
        decision, reason = ("allow", "")

    _emit(decision, reason)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

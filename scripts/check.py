"""Unified zero-token quality gate for the full-stack agentic template.

Checks file readability budgets, secret hygiene, backend lint/types/tests,
FastAPI -> TypeScript type sync, and frontend lint/types/tests.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"

MAX_SOURCE_LINES = 250
MAX_TEST_LINES = 200
MAX_MEMORY_LINES = 80

SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def _iter_project_code_files() -> list[Path]:
    """Collect hand-authored Python and TypeScript files across backend and frontend.

    Returns:
        Sorted list of source and test file paths excluding generated outputs.
    """
    roots = (BACKEND_DIR / "app", BACKEND_DIR / "tests", FRONTEND_DIR / "src")
    files: list[Path] = []
    for base in roots:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in {".py", ".ts", ".tsx"}:
                if path.name == "api.generated.ts":
                    continue
                files.append(path)
    return sorted(files)


def check_file_budgets_and_secrets() -> list[str]:
    """Verify soft line-count budgets and ensure no real secrets appear in code.

    Returns:
        List of error messages (empty when all checks pass).
    """
    errors: list[str] = []
    for path in _iter_project_code_files():
        text = path.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        is_test = "test" in path.name.lower() or "tests" in path.parts
        limit = MAX_TEST_LINES if is_test else MAX_SOURCE_LINES
        rel = path.relative_to(ROOT)

        if line_count > limit:
            errors.append(f"Line budget exceeded ({line_count} > {limit}): {rel}")

        for pattern in SECRET_PATTERNS:
            match = pattern.search(text)
            if match and "DUMMY_" not in match.group(0):
                errors.append(f"Potential secret detected in {rel}")

    memory_dir = ROOT / ".memory"
    if memory_dir.exists():
        for path in sorted(memory_dir.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            line_count = len(text.splitlines())
            rel = path.relative_to(ROOT)
            if line_count > MAX_MEMORY_LINES:
                errors.append(f"Memory doc budget exceeded ({line_count} > {MAX_MEMORY_LINES}): {rel}")
            for pattern in SECRET_PATTERNS:
                match = pattern.search(text)
                if match and "DUMMY_" not in match.group(0):
                    errors.append(f"Potential secret detected in {rel}")
    return errors


def _run_step(label: str, cmd: list[str], cwd: Path) -> bool:
    """Run one verification command and report pass/fail concisely.

    Args:
        label: Human-readable step name.
        cmd: Command arguments to run.
        cwd: Directory where the command executes.

    Returns:
        `True` if the command exited with code 0, otherwise `False`.
    """
    print(f"==> {label}", flush=True)
    result = subprocess.run(cmd, cwd=cwd)
    return result.returncode == 0


def main() -> int:
    """Execute repository checks in fail-fast order.

    Supports `--fast` for snappy pre-commit checks (file budgets, secrets,
    Ruff, and Oxlint) or the full verification suite by default.

    Returns:
        `0` when every check passes, `1` otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Run only sub-second hygiene + linter checks (for Git pre-commit).",
    )
    args = parser.parse_args()

    hygiene_errors = check_file_budgets_and_secrets()
    if hygiene_errors:
        print("==> File budget & secret checks FAILED:")
        for err in hygiene_errors:
            print(f"  - {err}")
        return 1
    print("==> File budget & secret checks OK", flush=True)

    npm_bin = shutil.which("npm") or "npm"
    if args.fast:
        fast_steps: list[tuple[str, list[str], Path]] = []
        if (BACKEND_DIR / ".venv").exists():
            fast_steps.append(("Backend Ruff lint", ["uv", "run", "ruff", "check", "."], BACKEND_DIR))
        if (FRONTEND_DIR / "node_modules").exists():
            fast_steps.append(("Frontend oxlint", [npm_bin, "run", "lint"], FRONTEND_DIR))
        for label, cmd, cwd in fast_steps:
            if not _run_step(label, cmd, cwd):
                print(f"FAILED: {label}", file=sys.stderr)
                return 1
        print("\nFast checks passed.")
        return 0

    steps: list[tuple[str, list[str], Path]] = [
        ("Backend Ruff lint", ["uv", "run", "ruff", "check", "."], BACKEND_DIR),
        ("Backend ty typecheck", ["uv", "run", "ty", "check"], BACKEND_DIR),
        ("Backend pytest", ["uv", "run", "pytest"], BACKEND_DIR),
        (
            "OpenAPI -> TypeScript type sync check",
            [sys.executable, str(ROOT / "scripts" / "sync_types.py"), "--check"],
            ROOT,
        ),
        ("Frontend oxlint", [npm_bin, "run", "lint"], FRONTEND_DIR),
        ("Frontend tsc typecheck", [npm_bin, "run", "typecheck"], FRONTEND_DIR),
        ("Frontend Vitest", [npm_bin, "run", "test"], FRONTEND_DIR),
    ]

    for label, cmd, cwd in steps:
        if not _run_step(label, cmd, cwd):
            print(f"FAILED: {label}", file=sys.stderr)
            return 1

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

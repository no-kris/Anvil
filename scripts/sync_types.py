"""Sync FastAPI Pydantic schemas -> frontend TypeScript types via OpenAPI."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"
GENERATED_TS = FRONTEND_DIR / "src" / "types" / "api.generated.ts"


def _run(cmd: list[str], cwd: Path) -> None:
    """Execute a subprocess command and raise cleanly on non-zero exit.

    Args:
        cmd: Argument vector to invoke.
        cwd: Working directory for execution.

    Returns:
        None.
    """
    subprocess.run(cmd, cwd=cwd, check=True)


def sync_types(*, check_only: bool = False) -> int:
    """Export FastAPI OpenAPI JSON and regenerate `api.generated.ts`.

    Args:
        check_only: When True, fail with exit code 1 if regenerated output
            differs from the currently committed `api.generated.ts`.

    Returns:
        Process exit code (`0` when up to date, `1` on drift in check mode).
    """
    before = GENERATED_TS.read_text(encoding="utf-8") if GENERATED_TS.exists() else None

    _run(["uv", "run", "python", str(ROOT / "scripts" / "export_openapi.py")], cwd=BACKEND_DIR)

    npm_bin = shutil.which("npm") or "npm"
    _run([npm_bin, "run", "gen:types"], cwd=FRONTEND_DIR)

    after = GENERATED_TS.read_text(encoding="utf-8")
    if check_only and before != after:
        if before is not None:
            GENERATED_TS.write_text(before, encoding="utf-8")
        print(
            "ERROR: frontend/src/types/api.generated.ts is out of sync with FastAPI.\n"
            "Run: python scripts/sync_types.py",
            file=sys.stderr,
        )
        return 1

    print(f"Synced TypeScript API types -> {GENERATED_TS.relative_to(ROOT)}")
    return 0


def main() -> int:
    """Parse CLI flags and run OpenAPI-to-TypeScript synchronization.

    Returns:
        Process exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify generated TypeScript types are up to date without leaving changes.",
    )
    args = parser.parse_args()
    return sync_types(check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())

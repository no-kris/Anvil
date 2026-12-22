"""Copy the reusable agentic engineering kit into any target project directory.

Examples:
    python scripts/install_kit.py ../my-app --mode harness
    python scripts/install_kit.py ../my-app --mode docker --dry-run
    python scripts/install_kit.py ../new-project --mode full
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

TEMPLATE_ROOT = Path(__file__).resolve().parents[1]

SKIP_NAMES = {
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "coverage",
    ".env",
    "openapi.json",
}

HARNESS_PATHS: tuple[str, ...] = (
    "AGENTS.md",
    "CLAUDE.md",
    ".cursor/rules/project.mdc",
    ".github/copilot-instructions.md",
    ".agents",
    ".memory",
    ".githooks",
    "docs/glossary.md",
    "scripts/check.py",
    "scripts/export_openapi.py",
    "scripts/sync_types.py",
)

DOCKER_PATHS: tuple[str, ...] = (
    *HARNESS_PATHS,
    "docker",
    "docker-compose.yml",
    ".dockerignore",
    "docs/docker-sandbox.md",
)

FULL_PATHS: tuple[str, ...] = (
    *DOCKER_PATHS,
    ".github/workflows/ci.yml",
    ".gitignore",
    ".editorconfig",
    "backend",
    "frontend",
)

MODE_MAP: dict[str, tuple[str, ...]] = {
    "harness": HARNESS_PATHS,
    "docker": DOCKER_PATHS,
    "full": FULL_PATHS,
}


def _iter_source_files(rel_entries: tuple[str, ...]) -> list[Path]:
    """Expand relative template paths into concrete files excluding build/env artifacts.

    Args:
        rel_entries: Tuple of relative file or directory paths in `TEMPLATE_ROOT`.

    Returns:
        Sorted list of relative file paths to copy.
    """
    selected: list[Path] = []
    for entry in rel_entries:
        src = TEMPLATE_ROOT / entry
        if not src.exists():
            continue
        if src.is_file():
            selected.append(Path(entry))
            continue
        for child in src.rglob("*"):
            if not child.is_file():
                continue
            rel = child.relative_to(TEMPLATE_ROOT)
            if any(part in SKIP_NAMES for part in rel.parts):
                continue
            if child.name.startswith(".env.") and child.name != ".env.example":
                continue
            selected.append(rel)
    return sorted(set(selected))


def install_kit(
    target_dir: Path,
    *,
    mode: str = "harness",
    force: bool = False,
    dry_run: bool = False,
) -> tuple[int, int]:
    """Copy selected template files into `target_dir` without clobbering by default.

    Args:
        target_dir: Destination repository root directory.
        mode: Copy profile (`harness`, `docker`, or `full`).
        force: Overwrite existing destination files when True.
        dry_run: Preview actions without writing any files when True.

    Returns:
        Tuple of `(copied_count, skipped_count)`.
    """
    files = _iter_source_files(MODE_MAP[mode])
    copied = 0
    skipped = 0

    for rel in files:
        src = TEMPLATE_ROOT / rel
        dst = target_dir / rel
        if dst.exists() and not force:
            skipped += 1
            if dry_run:
                print(f"[skip] {rel}")
            continue
        copied += 1
        if dry_run:
            print(f"[copy] {rel}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    return copied, skipped


def main() -> int:
    """Parse CLI arguments and install the selected template kit.

    Returns:
        Process exit code (`0` on success, `1` on invalid target).
    """
    parser = argparse.ArgumentParser(description="Drop this agentic template into another project.")
    parser.add_argument("target", type=Path, help="Destination project directory.")
    parser.add_argument(
        "--mode",
        choices=tuple(MODE_MAP.keys()),
        default="harness",
        help="harness (rules/skills/hooks/scripts), docker (+ Tinyproxy sandbox), or full (+ app).",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite existing files.")
    parser.add_argument("--dry-run", action="store_true", help="List files without copying.")
    args = parser.parse_args()

    target = args.target.resolve()
    if target == TEMPLATE_ROOT:
        print("ERROR: Target directory cannot be the template repository itself.", file=sys.stderr)
        return 1

    copied, skipped = install_kit(target, mode=args.mode, force=args.force, dry_run=args.dry_run)
    action = "Would copy" if args.dry_run else "Copied"
    print(f"{action} {copied} file(s) to {target} (skipped {skipped} existing).")
    if not args.dry_run:
        print("Next step in target repo: git config core.hooksPath .githooks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

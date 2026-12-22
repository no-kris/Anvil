"""Export the FastAPI OpenAPI schema offline without running a server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import create_app  # noqa: E402


def export_openapi(output_path: Path) -> Path:
    """Serialize `create_app().openapi()` deterministically to JSON.

    Args:
        output_path: Destination file path for the OpenAPI schema JSON.

    Returns:
        Resolved path of the written OpenAPI schema file.
    """
    app = create_app()
    schema = app.openapi()
    output_path.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output_path


def main() -> int:
    """CLI entry point writing `backend/openapi.json`.

    Returns:
        Process exit code (`0` on success).
    """
    target = BACKEND_DIR / "openapi.json"
    export_openapi(target)
    print(f"Exported OpenAPI schema -> {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

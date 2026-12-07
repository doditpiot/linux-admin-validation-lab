#!/usr/bin/env python3
"""Read and validate a JSON configuration file (extended version of the lab prgrm1.py bench)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "parametres.example.json"


def load_and_validate_config(config_path: Path) -> dict[str, Any]:
    """Load JSON config from config_path and enforce required keys and value ranges."""
    raw = config_path.read_text(encoding="utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Configuration root must be a JSON object")

    for key in ("produit", "port", "actif"):
        if key not in data:
            raise KeyError(f"Missing required key: {key}")

    produit = data["produit"]
    port = data["port"]
    actif = data["actif"]

    if not isinstance(produit, str) or not produit.strip():
        raise ValueError("'produit' must be a non-empty string")
    if isinstance(port, bool) or not isinstance(port, int) or not (1 <= port <= 65535):
        raise ValueError("'port' must be an integer between 1 and 65535")
    if not isinstance(actif, bool):
        raise ValueError("'actif' must be a boolean")

    return {"produit": produit, "port": port, "actif": actif}


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    target = Path(args[0]) if args else DEFAULT_CONFIG
    try:
        cfg = load_and_validate_config(target)
    except (FileNotFoundError, PermissionError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    print(f"PASS: produit={cfg['produit']} port={cfg['port']} actif={cfg['actif']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

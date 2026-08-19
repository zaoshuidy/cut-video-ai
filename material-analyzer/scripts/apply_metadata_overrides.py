#!/usr/bin/env python3
"""Merge human-reviewed semantic fields into generated asset metadata."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--overrides", required=True, type=Path)
    args = parser.parse_args()

    inventory_path = args.inventory.resolve()
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    overrides = json.loads(args.overrides.resolve().read_text(encoding="utf-8"))
    applied = 0

    for asset in inventory["assets"]:
        override = overrides.get(asset["filename"])
        if not override:
            continue
        asset.update(override)
        metadata_path = inventory_path.parent / "metadata" / asset["asset_id"] / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata.update(override)
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        applied += 1

    inventory_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"overrides_applied": applied, "asset_count": len(inventory["assets"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()


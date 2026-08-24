from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any

from pipeline_contracts import load_json, validate_document


def _merge_ranges(ranges: list[list[float]]) -> list[list[float]]:
    merged: list[list[float]] = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def compile_patch(edit_plan: dict[str, Any], patch_plan: dict[str, Any]) -> dict[str, Any]:
    validate_document("patch_plan", patch_plan, edit_plan=edit_plan)
    plan = copy.deepcopy(edit_plan)
    patch = copy.deepcopy(patch_plan)
    affected = _merge_ranges(
        [[float(item["range_sec"][0]), float(item["range_sec"][1])] for item in patch["patches"]]
    )
    return {
        "version": "1.0",
        "project_id": plan["project"]["id"],
        "canonical_editor": plan["project"]["canonical_editor"],
        "rebuild_all": patch["rebuild_all"],
        "affected_ranges": affected,
        "render_mode": "final" if patch["rebuild_all"] else plan["render"]["patch_mode"],
        "operations": patch["patches"],
        "invalidation": {
            "ranges": affected,
            "media": sorted({
                "audio" if item["target"] == "audio" else "video"
                for item in patch["patches"]
            }),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile timestamped review feedback into a local patch manifest.")
    parser.add_argument("edit_plan")
    parser.add_argument("patch_plan")
    parser.add_argument("--output")
    args = parser.parse_args()
    manifest = compile_patch(load_json(args.edit_plan), load_json(args.patch_plan))
    encoded = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(encoded, encoding="utf-8")
        print(args.output)
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

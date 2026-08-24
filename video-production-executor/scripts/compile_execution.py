from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any

from pipeline_contracts import load_json, validate_document


def compile_execution(edit_plan: dict[str, Any]) -> dict[str, Any]:
    validate_document("edit_plan", edit_plan)
    plan = copy.deepcopy(edit_plan)
    project = plan["project"]
    render = plan["render"]
    provider_tasks = [
        {
            "request_id": request["id"],
            "provider": request["provider"],
            "kind": request["kind"],
            "cache_key": request["cache_key"],
            "required": request["required"],
            "fallback_providers": request.get("fallback_providers", []),
        }
        for request in plan["asset_requests"]
    ]
    return {
        "version": "1.0",
        "project_id": project["id"],
        "canonical_editor": project["canonical_editor"],
        "dry_run": True,
        "stages": [
            {
                "id": "preflight",
                "execution": "sequential",
                "mutates_timeline": False,
                "checks": ["contract", "assets", "cache", "provider_availability"],
            },
            {
                "id": "providers",
                "execution": "parallel",
                "mutates_timeline": False,
                "tasks": provider_tasks,
            },
            {
                "id": "timeline",
                "execution": "sequential",
                "mutates_timeline": True,
                "editor": project["canonical_editor"],
                "segments": plan["timeline"],
                "visual_events": plan["visual_events"],
                "captions": plan["captions"],
                "audio": plan["audio"],
            },
            {
                "id": "proxy",
                "execution": "sequential",
                "mutates_timeline": False,
                "mode": render["rough_mode"],
                "max_runs": None,
            },
            {
                "id": "qa",
                "execution": "sequential",
                "mutates_timeline": False,
                "gate": "open_edit.qc.gate",
            },
            {
                "id": "review",
                "execution": "human",
                "mutates_timeline": False,
                "mode": project["review_mode"],
            },
            {
                "id": "final",
                "execution": "sequential",
                "mutates_timeline": False,
                "mode": render["final_mode"],
                "max_runs": render["max_full_quality_renders"],
            },
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile an edit plan into an execution manifest.")
    parser.add_argument("edit_plan")
    parser.add_argument("--output")
    args = parser.parse_args()
    manifest = compile_execution(load_json(args.edit_plan))
    encoded = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(encoded, encoding="utf-8")
        print(args.output)
    else:
        print(encoded, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import argparse
import json

from pipeline_contracts import ContractValidationError, load_json, validate_document


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Creator OS video pipeline contract.")
    parser.add_argument("kind", choices=["edit_plan", "patch_plan", "pipeline_metrics"])
    parser.add_argument("path")
    parser.add_argument("--edit-plan", help="Required when validating a patch plan.")
    args = parser.parse_args()

    try:
        document = load_json(args.path)
        edit_plan = load_json(args.edit_plan) if args.edit_plan else None
        validate_document(args.kind, document, edit_plan=edit_plan)
    except (OSError, json.JSONDecodeError, ContractValidationError) as exc:
        print(f"INVALID {args.kind}: {exc}")
        return 1
    print(f"VALID {args.kind}: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

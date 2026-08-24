from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


SCHEMA_DIR = Path(__file__).resolve().parents[1] / "references"
SCHEMA_FILES = {
    "edit_plan": "edit-plan.schema.json",
    "patch_plan": "patch-plan.schema.json",
    "pipeline_metrics": "pipeline-metrics.schema.json",
}


class ContractValidationError(ValueError):
    pass


def _path(parts: list[Any]) -> str:
    result = ""
    for part in parts:
        if isinstance(part, int):
            result += f"[{part}]"
        else:
            result += ("." if result else "") + str(part)
    return result or "$"


def _error_path(error: Any) -> str:
    parts = list(error.absolute_path)
    if error.validator == "required":
        match = re.search(r"'([^']+)' is a required property", error.message)
        if match:
            parts.append(match.group(1))
    return _path(parts)


def _schema(kind: str) -> dict[str, Any]:
    try:
        name = SCHEMA_FILES[kind]
    except KeyError as exc:
        raise ValueError(f"unknown contract kind: {kind}") from exc
    with (SCHEMA_DIR / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _raise(path: str, message: str) -> None:
    raise ContractValidationError(f"{path}: {message}")


def validate_document(
    kind: str,
    document: dict[str, Any],
    *,
    edit_plan: dict[str, Any] | None = None,
) -> None:
    errors = sorted(
        Draft202012Validator(_schema(kind)).iter_errors(document),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        error = errors[0]
        _raise(_error_path(error), error.message)

    if kind == "edit_plan":
        segment_ids: set[str] = set()
        for index, segment in enumerate(document["timeline"]):
            segment_id = segment["id"]
            if segment_id in segment_ids:
                _raise(f"timeline[{index}].id", f"duplicate segment id {segment_id!r}")
            segment_ids.add(segment_id)
            if segment["source_out_sec"] <= segment["source_in_sec"]:
                _raise(
                    f"timeline[{index}].source_out_sec",
                    "must be greater than source_in_sec",
                )
        visual_event_ids: set[str] = set()
        for index, event in enumerate(document["visual_events"]):
            event_id = event["id"]
            if event_id in visual_event_ids:
                _raise(f"visual_events[{index}].id", f"duplicate visual event id {event_id!r}")
            visual_event_ids.add(event_id)
            if event["segment_id"] not in segment_ids:
                _raise(
                    f"visual_events[{index}].segment_id",
                    f"references unknown segment {event['segment_id']!r}",
                )
        asset_request_ids: set[str] = set()
        for index, request in enumerate(document["asset_requests"]):
            request_id = request["id"]
            if request_id in asset_request_ids:
                _raise(f"asset_requests[{index}].id", f"duplicate asset request id {request_id!r}")
            asset_request_ids.add(request_id)

    if kind == "patch_plan":
        if edit_plan is None:
            _raise("$", "edit_plan is required for patch boundary validation")
        validate_document("edit_plan", edit_plan)
        if document["project_id"] != edit_plan["project"]["id"]:
            _raise("project_id", "does not match edit_plan.project.id")
        if document["base_edit_plan_version"] != edit_plan["version"]:
            _raise("base_edit_plan_version", "does not match edit_plan.version")
        duration = float(edit_plan["project"]["duration_target_sec"])
        seen: set[str] = set()
        for index, patch in enumerate(document["patches"]):
            patch_id = patch["id"]
            if patch_id in seen:
                _raise(f"patches[{index}].id", f"duplicate patch id {patch_id!r}")
            seen.add(patch_id)
            start, end = map(float, patch["range_sec"])
            if end <= start or end > duration:
                _raise(
                    f"patches[{index}].range_sec",
                    f"must satisfy 0 <= start < end <= {duration}",
                )
            if patch["action"] == "rebuild" and not document["rebuild_all"]:
                _raise(
                    f"patches[{index}].action",
                    "rebuild requires rebuild_all=true",
                )


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8-sig") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ContractValidationError("$: contract root must be an object")
    return value

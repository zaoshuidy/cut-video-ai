from __future__ import annotations

from typing import Any


TIMING_FIELDS = (
    "planning_time",
    "asset_analysis_time",
    "a_roll_time",
    "mg_time",
    "broll_time",
    "image_generation_time",
    "audio_time",
    "proxy_render_time",
    "qa_time",
    "user_revision_time",
    "final_render_time",
    "total_time",
)

COUNT_FIELDS = (
    "llm_calls",
    "tool_calls",
    "full_render_count",
    "proxy_render_count",
    "image_generation_count",
    "generated_asset_reuse",
    "timeline_rebuild_count",
    "patch_count",
    "planning_count",
    "major_review_count",
)


def new_metrics(project_id: str) -> dict[str, Any]:
    if not project_id.strip():
        raise ValueError("project_id is required")
    return {
        "version": "1.0",
        "project_id": project_id,
        "timings_sec": {field: None for field in TIMING_FIELDS},
        "counts": {field: 0 for field in COUNT_FIELDS},
    }


def record_timing(metrics: dict[str, Any], field: str, elapsed_sec: float) -> None:
    if field not in TIMING_FIELDS:
        raise KeyError(f"unknown timing field: {field}")
    value = float(elapsed_sec)
    if value < 0:
        raise ValueError("elapsed_sec must be non-negative")
    metrics["timings_sec"][field] = value


def record_count(metrics: dict[str, Any], field: str, amount: int = 1) -> None:
    if field not in COUNT_FIELDS:
        raise KeyError(f"unknown count field: {field}")
    value = int(amount)
    if value < 0:
        raise ValueError("amount must be non-negative")
    metrics["counts"][field] += value

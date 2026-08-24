from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "video-production-executor" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from compile_execution import compile_execution  # noqa: E402
from compile_patch import compile_patch  # noqa: E402
from pipeline_metrics import new_metrics, record_count, record_timing  # noqa: E402
from pipeline_contracts import ContractValidationError, validate_document  # noqa: E402
from provider_routing import ProviderUnavailableError, select_voice_provider  # noqa: E402


def valid_edit_plan() -> dict:
    return {
        "version": "1.0",
        "project": {
            "id": "video_001_v10_1",
            "format": "founder_diary",
            "duration_target_sec": 75.0,
            "aspect_ratio": "9:16",
            "fps": 30,
            "canonical_editor": "openedit",
            "review_mode": "single",
        },
        "story": {
            "hook": "白天实习，晚上做一次真实创业实验。",
            "core_conflict": "没有团队但要完成真实交付。",
            "payoff": "展示一次真实行动和反馈。",
            "ending": "结果仍未知，继续验证。",
        },
        "timeline": [
            {
                "id": "S001",
                "type": "a_roll",
                "track": "V1",
                "source": {"asset_id": "ASSET_001"},
                "source_in_sec": 12.2,
                "source_out_sec": 18.6,
                "timeline_start_sec": 0.0,
                "purpose": "hook",
            },
            {
                "id": "S002",
                "type": "b_roll",
                "track": "V2",
                "source": {"asset_id": "ASSET_002"},
                "source_in_sec": 0.0,
                "source_out_sec": 5.0,
                "timeline_start_sec": 6.4,
                "purpose": "action evidence",
            },
        ],
        "visual_events": [
            {
                "id": "V001",
                "segment_id": "S001",
                "type": "hyperframes",
                "template": "HF_KEYWORD_01",
                "offset_sec": 2.1,
                "duration_sec": 1.2,
                "props": {"text": "一个人的创业实验"},
            }
        ],
        "asset_requests": [
            {
                "id": "R001",
                "kind": "image",
                "provider": "existing_assets",
                "required": True,
                "cache_key": "image-existing-001",
                "brief": "Search the existing library first.",
            },
            {
                "id": "R002",
                "kind": "voice",
                "provider": "voice",
                "required": True,
                "cache_key": "voice-main-001",
                "brief": "Use existing approved audio or a consent-safe provider.",
            },
        ],
        "audio": {
            "voice_asset_id": "VOICE_001",
            "target_lufs": -16.0,
            "true_peak_dbtp": -1.0,
            "voice_provider_order": ["existing_audio", "cosyvoice", "voxcpm", "chatcut"],
            "voice_clone_consent": False,
        },
        "captions": {
            "enabled": True,
            "source": "word_aligned_transcript",
            "template": "HF_CAPTION_01",
            "safe_margin_px": 72,
        },
        "render": {
            "rough_mode": "proxy",
            "patch_mode": "preview-chunks",
            "final_mode": "final",
            "max_full_quality_renders": 1,
        },
    }


def valid_patch_plan() -> dict:
    return {
        "version": "1.0",
        "project_id": "video_001_v10_1",
        "base_edit_plan_version": "1.0",
        "rebuild_all": False,
        "patches": [
            {
                "id": "P001",
                "range_sec": [5.0, 9.0],
                "target": "timeline",
                "action": "tighten",
                "instruction": "Tighten the opening without changing the story order.",
            },
            {
                "id": "P002",
                "range_sec": [24.0, 29.0],
                "target": "b_roll",
                "action": "replace",
                "instruction": "Replace only this B-roll range.",
            },
            {
                "id": "P003",
                "range_sec": [47.0, 50.0],
                "target": "captions",
                "action": "reposition",
                "instruction": "Move the caption upward inside the safe area.",
            },
        ],
    }


class EditPlanContractTests(unittest.TestCase):
    def test_valid_edit_plan_passes(self) -> None:
        validate_document("edit_plan", valid_edit_plan())

    def test_unknown_top_level_key_is_rejected(self) -> None:
        plan = valid_edit_plan()
        plan["unexpected"] = True

        with self.assertRaisesRegex(ContractValidationError, r"^\$:"):
            validate_document("edit_plan", plan)

    def test_missing_source_reports_exact_path(self) -> None:
        plan = valid_edit_plan()
        del plan["timeline"][0]["source"]

        with self.assertRaisesRegex(ContractValidationError, r"timeline\[0\]\.source"):
            validate_document("edit_plan", plan)

    def test_unknown_segment_reference_is_rejected(self) -> None:
        plan = valid_edit_plan()
        plan["visual_events"][0]["segment_id"] = "S999"

        with self.assertRaisesRegex(ContractValidationError, r"visual_events\[0\]\.segment_id"):
            validate_document("edit_plan", plan)

    def test_source_range_must_be_positive(self) -> None:
        plan = valid_edit_plan()
        plan["timeline"][0]["source_out_sec"] = 12.2

        with self.assertRaisesRegex(ContractValidationError, r"timeline\[0\]\.source_out_sec"):
            validate_document("edit_plan", plan)

    def test_duplicate_visual_event_id_is_rejected_with_exact_path(self) -> None:
        plan = valid_edit_plan()
        duplicate = copy.deepcopy(plan["visual_events"][0])
        duplicate["segment_id"] = "S002"
        plan["visual_events"].append(duplicate)

        with self.assertRaisesRegex(ContractValidationError, r"visual_events\[1\]\.id"):
            validate_document("edit_plan", plan)

    def test_duplicate_asset_request_id_is_rejected_with_exact_path(self) -> None:
        plan = valid_edit_plan()
        duplicate = copy.deepcopy(plan["asset_requests"][0])
        duplicate["kind"] = "video"
        duplicate["provider"] = "chatcut"
        duplicate["cache_key"] = "video-duplicate-001"
        plan["asset_requests"].append(duplicate)

        with self.assertRaisesRegex(ContractValidationError, r"asset_requests\[2\]\.id"):
            validate_document("edit_plan", plan)

    def test_voice_provider_order_must_match_canonical_sequence(self) -> None:
        plan = valid_edit_plan()
        plan["audio"]["voice_provider_order"] = ["chatcut", "voxcpm", "cosyvoice", "existing_audio"]

        with self.assertRaisesRegex(ContractValidationError, r"audio\.voice_provider_order"):
            validate_document("edit_plan", plan)

    def test_voice_provider_order_cannot_omit_required_entries(self) -> None:
        plan = valid_edit_plan()
        plan["audio"]["voice_provider_order"] = ["existing_audio"]

        with self.assertRaisesRegex(ContractValidationError, r"audio\.voice_provider_order"):
            validate_document("edit_plan", plan)


class PatchContractTests(unittest.TestCase):
    def test_valid_patch_plan_passes(self) -> None:
        validate_document("patch_plan", valid_patch_plan(), edit_plan=valid_edit_plan())

    def test_patch_outside_target_duration_is_rejected(self) -> None:
        patch = valid_patch_plan()
        patch["patches"][0]["range_sec"] = [74.0, 80.0]

        with self.assertRaisesRegex(ContractValidationError, r"patches\[0\]\.range_sec"):
            validate_document("patch_plan", patch, edit_plan=valid_edit_plan())

    def test_full_rebuild_action_requires_explicit_rebuild_all(self) -> None:
        patch = valid_patch_plan()
        patch["patches"][0]["action"] = "rebuild"

        with self.assertRaisesRegex(ContractValidationError, r"patches\[0\]\.action"):
            validate_document("patch_plan", patch, edit_plan=valid_edit_plan())

    def test_patch_base_edit_plan_version_must_match_edit_plan_version(self) -> None:
        patch = valid_patch_plan()
        patch["base_edit_plan_version"] = "2.0"

        with self.assertRaisesRegex(ContractValidationError, r"base_edit_plan_version"):
            validate_document("patch_plan", patch, edit_plan=valid_edit_plan())

    def test_duplicate_patch_id_is_rejected_with_exact_path(self) -> None:
        patch = valid_patch_plan()
        duplicate = copy.deepcopy(patch["patches"][0])
        duplicate["target"] = "audio"
        duplicate["action"] = "gain"
        duplicate["instruction"] = "Raise the voiceover level only in this window."
        patch["patches"].append(duplicate)

        with self.assertRaisesRegex(ContractValidationError, r"patches\[3\]\.id"):
            validate_document("patch_plan", patch, edit_plan=valid_edit_plan())


class CompilerTests(unittest.TestCase):
    def test_execution_compiler_parallelizes_only_independent_provider_work(self) -> None:
        manifest = compile_execution(valid_edit_plan())

        self.assertEqual(manifest["canonical_editor"], "openedit")
        self.assertEqual(
            [stage["id"] for stage in manifest["stages"]],
            ["preflight", "providers", "timeline", "proxy", "qa", "review", "final"],
        )
        provider_stage = manifest["stages"][1]
        self.assertEqual(provider_stage["execution"], "parallel")
        self.assertEqual({task["request_id"] for task in provider_stage["tasks"]}, {"R001", "R002"})
        self.assertEqual(manifest["stages"][2]["execution"], "sequential")
        self.assertEqual(manifest["stages"][-1]["max_runs"], 1)

    def test_patch_compiler_limits_invalidation_to_requested_ranges(self) -> None:
        manifest = compile_patch(valid_edit_plan(), valid_patch_plan())

        self.assertFalse(manifest["rebuild_all"])
        self.assertEqual(manifest["render_mode"], "preview-chunks")
        self.assertEqual(manifest["affected_ranges"], [[5.0, 9.0], [24.0, 29.0], [47.0, 50.0]])
        self.assertNotIn("full_timeline", manifest)

    def test_patch_compiler_does_not_mutate_inputs(self) -> None:
        plan = valid_edit_plan()
        patch = valid_patch_plan()
        before_plan = copy.deepcopy(plan)
        before_patch = copy.deepcopy(patch)

        compile_patch(plan, patch)

        self.assertEqual(plan, before_plan)
        self.assertEqual(patch, before_patch)


class ProviderRoutingTests(unittest.TestCase):
    def test_voice_provider_falls_through_without_blocking_the_lane(self) -> None:
        selected = select_voice_provider(
            ["existing_audio", "cosyvoice", "voxcpm", "chatcut"],
            {"existing_audio": False, "cosyvoice": False, "voxcpm": True, "chatcut": True},
            voice_clone_consent=False,
        )

        self.assertEqual(selected, "voxcpm")

    def test_custom_voice_provider_is_skipped_without_consent(self) -> None:
        selected = select_voice_provider(
            ["chatcut_custom_voice", "chatcut"],
            {"chatcut_custom_voice": True, "chatcut": True},
            voice_clone_consent=False,
        )

        self.assertEqual(selected, "chatcut")

    def test_voice_provider_raises_only_after_every_allowed_provider_fails(self) -> None:
        with self.assertRaises(ProviderUnavailableError):
            select_voice_provider(
                ["existing_audio", "cosyvoice", "voxcpm", "chatcut"],
                {"existing_audio": False, "cosyvoice": False, "voxcpm": False, "chatcut": False},
                voice_clone_consent=False,
            )


class PipelineMetricsTests(unittest.TestCase):
    def test_new_metrics_never_invent_elapsed_time(self) -> None:
        metrics = new_metrics("video_001_v10_1")

        self.assertTrue(all(value is None for value in metrics["timings_sec"].values()))
        self.assertTrue(all(value == 0 for value in metrics["counts"].values()))
        validate_document("pipeline_metrics", metrics)

    def test_metrics_updates_are_explicit_and_local(self) -> None:
        metrics = new_metrics("video_001_v10_1")

        record_timing(metrics, "planning_time", 12.5)
        record_count(metrics, "tool_calls", 3)

        self.assertEqual(metrics["timings_sec"]["planning_time"], 12.5)
        self.assertEqual(metrics["counts"]["tool_calls"], 3)
        self.assertIsNone(metrics["timings_sec"]["asset_analysis_time"])


if __name__ == "__main__":
    unittest.main()

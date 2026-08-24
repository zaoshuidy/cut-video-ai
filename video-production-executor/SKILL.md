---
name: video-production-executor
description: Use when an approved edit_plan.json must become one editable rough cut or final video, when provider work must be coordinated, or when timestamped review feedback must be applied as a bounded local patch.
---

# Video Production Executor

## Core principle

Execute the contract. Do not direct the video again.

The Director decides story and visuals once. This skill validates that decision, reuses cached work, coordinates providers, builds one canonical timeline, runs QA, and changes only reviewed ranges.

## Required inputs

- Approved `edit_plan.json`.
- Current asset registry and material audit.
- Pinned OpenEdit project or a ChatCut project selected as the sole canonical editor.
- `patch_plan.json` only for review revisions.

Read `references/execution-contract.md` before timeline work, `references/provider-routing.md` when any asset request exists, and `references/qa-contract.md` before rendering.

## Build workflow

1. Run `scripts/validate_contract.py edit_plan <path>`.
2. Repair only the failing JSON path. Never ask the Director to regenerate a valid plan because one field is wrong.
3. Query the canonical editor and asset registry before every mutation. Never guess asset hashes, clip IDs, durations, transcript state, or track IDs.
4. Run `scripts/compile_execution.py <edit-plan> --output <execution-manifest>`.
5. Execute provider tasks marked parallel concurrently when their inputs are independent. Reuse any result with an unchanged cache key.
6. Stop before timeline assembly if a required provider has exhausted its fallbacks. Continue when only optional requests fail.
7. Assemble exactly one canonical timeline in manifest order. Use structured operations first; use OpenEdit `run_script` only for a batch that structured operations cannot express.
8. Use HyperFrames for production MG. Set Remotion aside unless the edit plan records a specific HyperFrames gap.
9. Render a proxy, read the render job and QC report, and fix only the failing operation.
10. Deliver the rough cut with the editable project for the single main review.
11. Apply timestamped feedback through the patch workflow below.
12. Run final QA, then render final once.
13. Update `pipeline_metrics.json`, production memory, and reusable asset records with measured values only.

## Canonical editor rule

`edit_plan.project.canonical_editor` is immutable after approval.

- `openedit`: use `open-edit-mcp` for reads, mutations, preview chunks, proxy, final, and job polling.
- `chatcut`: use the `chatcut` skill and its current tools for the whole canonical project.

ChatCut may still provide music, voice, captions, or generated assets to OpenEdit. Provider output must return as a file/asset plus metadata; it must not create a second maintained timeline.

## Provider fallback

For voice, call `select_voice_provider` with the ordered list and current availability. Prefer existing approved audio. Skip unavailable providers immediately. Skip custom/cloned voice without explicit consent. One provider failure does not block other asset, MG, or timeline-preparation tasks.

Never place credentials in contracts or logs.

## Local patch workflow

1. Convert timestamped feedback into `patch_plan.json` using the patch schema.
2. Keep `rebuild_all=false` unless the user explicitly requests a whole-video rebuild.
3. Run `scripts/validate_contract.py patch_plan <patch> --edit-plan <edit-plan>`.
4. Run `scripts/compile_patch.py <edit-plan> <patch> --output <patch-manifest>`.
5. Query current clip/item IDs only inside the affected ranges.
6. Apply only listed operations and necessary adjacent transition fixes.
7. Render `preview-chunks` for affected ranges. Do not full-render after each patch.
8. Run range-relevant QA. Final rendering remains a separate last step.

Do not alter the global script, story, format, visual system, canonical editor, or unaffected ranges during a local patch.

## QA and render rules

- Reuse OpenEdit's existing QC gate for streams, duration, sync, black/frozen frames, silence, overlays, and thumbnail evidence.
- Check timeline gaps, missing assets, invalid clips, overlap, captions, privacy masks, and representative visual frames before user review.
- Proxy is for complete rough-cut review; preview chunks are for patches; final is full quality.
- The normal path permits one full-quality final render.
- Deliver the editable project with every review and final artifact.

## Metrics

Initialize metrics with `new_metrics(project_id)`. Unknown elapsed times remain `null`. Counters begin at zero and change only when the event actually happens.

Record planning count, tool calls, proxy/final renders, provider generations and reuse, timeline rebuilds, patches, main reviews, and measured stage timings.

## Stop conditions

Stop and report a bounded blocker when:

- the contract remains invalid after three path-local repairs;
- a required asset has no allowed provider or fallback;
- the canonical editor is unavailable;
- timeline revision changed outside this execution;
- QA exposes a failure that cannot be mapped to a specific operation.

Do not hide failure by changing the plan, adding a second timeline, lowering final requirements, or skipping QA.

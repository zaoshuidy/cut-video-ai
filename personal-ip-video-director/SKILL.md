---
name: personal-ip-video-director
description: Use when starting, planning, scripting, or structurally revising a personal IP, founder diary, project record, AI tool test, tutorial, failure story, or opinion short video before timeline execution.
---

# Personal IP Video Director

## Core principle

Think once. Produce one complete creative contract that another skill can execute without repeated creative decisions.

This skill owns planning. It never edits a timeline, calls FFmpeg, writes Remotion code, invokes generation providers, or renders media.

## Required outputs

Create together:

1. `full_plan.md`, using `templates/full-plan.md`.
2. `edit_plan.json`, conforming to the Executor's `edit-plan.schema.json`.

Do not create separate episode brief, script, director plan, visual board, and asset map approval rounds. Those concepts remain sections inside the full plan and fields inside the JSON contract.

## Inputs

Read only what the episode needs:

- `references/identity.md` and `references/narrative-rules.md` before writing.
- `references/visual-language.md` before choosing shots or MG.
- `references/editing-rules.md` before selecting an editor or provider.
- `references/reference-analysis.md` only when a new benchmark is needed.
- `Creator_OS/06_Production_Memory/production_memory.json` when present.
- `Creator_OS/03_Material_Library/asset_registry.json` and the current episode's material audit.
- One format file from `assets/formats/` as a starting strategy.

Treat absent evidence as `unknown`. Never invent results, customers, metrics, failure, emotion, or available footage.

## One planning pass

1. Lock the viewer question, real action, evidence, unknown result, and risk boundary.
2. Select the closest format. Adjust it when the material requires; do not force content into a template.
3. Search real footage and existing assets before requesting generation.
4. Write the script, story beats, pacing, visual strategy, shot decisions, audio plan, captions, asset requests, and risks in one pass.
5. Assign stable IDs to every timeline segment, visual event, and asset request.
6. Select exactly one `canonical_editor`: `openedit` by default, or `chatcut` when its script-first/cloud workflow is clearly better for the whole project.
7. Set `review_mode=single` by default.
8. Run the Executor's validator. Repair only the reported JSON path; do not replan the video.

## Approval gate

Present `full_plan.md` and a concise `edit_plan.json` summary together for one approval.

Use `review_mode=double` only when at least one condition applies:

- sensitive identity, privacy, legal, or factual risk;
- paid generation or material external cost;
- voice cloning, which also requires explicit consent;
- a new recurring character or visual identity;
- materially uncertain story direction with no evidence-backed choice.

After approval, call `video-production-executor`. Do not ask the user to choose MCP tools, providers, CLIs, or internal skills.

## Visual decisions

Use this order:

1. Real footage that proves the line.
2. Real screen recording that shows the action.
3. Existing B-roll or approved library asset.
4. Reusable HyperFrames component for information.
5. ChatCut or external generation only for an unresolved gap.

Every MG or generated visual must state what it explains that real footage cannot. If the answer is unclear, remove it.

Use HyperFrames for production MG. Mark Remotion as an exception only when a named requirement cannot be achieved efficiently with an existing or reusable HyperFrames template.

## Revision boundary

Timestamped rough-cut feedback goes directly to `video-production-executor` as a `patch_plan.json` request.

Return to full Director planning only when the user explicitly asks for a whole-video rebuild or changes the story, factual premise, target format, or canonical editor.

## Completion handoff

Hand the Executor:

- approved `full_plan.md`;
- validated `edit_plan.json`;
- asset registry and material-audit paths;
- explicit unknowns and optional asset requests;
- approval record and risk exceptions.

The handoff is incomplete if any source, segment reference, duration, or canonical editor remains ambiguous.

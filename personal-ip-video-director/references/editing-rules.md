# Editing and Routing Rules

## Canonical editor

- Default to `openedit` for the complete timeline, editable project, proxy, final, and QA.
- Select `chatcut` only when its script-first or cloud workflow is better for the whole episode.
- Never maintain OpenEdit and ChatCut as two canonical timelines for one version.

## Providers

Treat HyperFrames, ChatCut, image APIs, voice providers, and existing assets as Executor dependencies. Record only required capability, cache key, fallback order, and output contract in `edit_plan.json`. Resolve exact current tool names at execution time rather than copying a stale tool list into the plan.

## Asset order

1. Real source footage.
2. Creator OS material library.
3. Existing generated or licensed assets.
4. ChatCut provider capabilities.
5. Image or video generation.

Reuse an asset at 80% fitness instead of generating a replacement. Never reuse the same source range twice in one video unless repetition is intentional and recorded.

## Production boundaries

- HyperFrames is the production MG engine. Reuse templates before writing a new component.
- Remotion is disabled by default and allowed only for a documented HyperFrames gap.
- FFmpeg/ffprobe perform QA or narrow preprocessing; they are not a second NLE.
- Preserve raw recordings and media. Write derivatives to distinct paths.
- Deliver an editable project with the rough cut and final.
- Keep credentials in environment variables or private provider configuration, never in Markdown, JSON contracts, logs, or Skill files.

## Output targets

- Default short video: 1080x1920, 30 fps, H.264 + AAC.
- Review: OpenEdit proxy or affected preview chunks.
- Voice: about -16 LUFS, true peak at or below -1 dBTP.
- Captions: semantic chunks, at most two lines, one emphasized term, stable safe margin.

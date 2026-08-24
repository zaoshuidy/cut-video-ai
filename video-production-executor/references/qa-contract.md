# QA Contract

## Technical gate

Reuse `open_edit.qc.gate`; do not reimplement FFmpeg checks.

Require video and audio streams, expected duration, audio/video sync, successful decode, no new black/frozen spans, acceptable silence, and a valid representative thumbnail. Final output must meet the approved resolution and frame rate.

## Timeline gate

Check missing assets, invalid clip references, unintended overlap, empty tracks, unexpected gaps, duplicate source ranges, and an unchanged canonical-editor choice.

## Caption gate

Check empty or missing captions, excessive density, more than two lines, unsafe position, and missing emphasized terms. Inspect the hook, the densest caption block, and the ending at full source resolution.

## Visual gate

Use representative frames around cuts, MG, B-roll replacements, scene changes, and caption changes. First versions do not need a new visual-QA framework.

## Failure response

Map each failure to the smallest responsible operation, patch it, and re-render a proxy or affected preview chunks. Never rebuild the whole timeline for a local QA failure.

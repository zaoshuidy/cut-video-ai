# Execution Contract

## Stage order

`preflight → providers → timeline → proxy → QA → review → patch → final`

Provider tasks may run in parallel. Timeline mutations, render, QA, and final remain ordered.

## OpenEdit mapping

| Contract field | Preferred operation |
|---|---|
| Source path not yet ingested | `edit_project operation=ingest_local` |
| Timeline segment | `edit_project operation=add_clip` |
| Source timing change | `trim_clip` |
| B-roll replacement | `replace_clip_source` or remove/add within the same range |
| Speech gaps | `generate=silence_cuts`, then `apply_silence_gaps` |
| HyperFrames event | `add_hyperframes_overlay` |
| Voice/music gain | `set_audio_gain` |
| Complex validated batch | `run_script` only when no structured operation fits |
| Rough cut | `trigger_render mode=proxy` |
| Local patch review | `trigger_render mode=preview-chunks` with affected ranges |
| Final | `trigger_render mode=final` |

Call `query_project` before mutations. Compare the graph revision before and after each intentional batch. If another writer changed it, stop instead of appending to stale state.

## Screen recordings

Use the original active area, framed screen card, or sequential detail crops. Never stretch landscape footage or expose a random narrow strip. Apply privacy masks before review.

## Execution journal

For every stage record start/end time, input hash or cache key, operation IDs, editor revision, result, output path, and failure/fallback. The journal supports local retry and metrics; it is not a second timeline.

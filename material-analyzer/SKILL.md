---
name: material-analyzer
description: Analyze local video and image files for Creator OS, extract technical metadata and representative frames, then produce auditable JSON records describing content, emotion, usage, and suitable video positions. Use when importing, cataloging, searching, or matching media assets without modifying source files.
---

# Material Analyzer

Analyze source media read-only. Never rename, move, overwrite, or delete originals.

## Workflow

1. Resolve the source and output directories as absolute paths.
2. Run `scripts/analyze_media.py` to extract file hashes, dimensions, duration, codecs, audio presence, and contact sheets.
3. Inspect every image and every video contact sheet visually.
4. Complete each generated `metadata.json` using `references/metadata-schema.md`.
5. Separate observable facts from interpretation; use `null` or `unknown` when evidence is insufficient.
6. Record privacy risks before recommending an asset for publication.
7. Return an inventory summary, usable assets, missing assets, and analysis limitations.

On Windows, use `scripts/media_runtime.py` for FFmpeg discovery, pydub configuration, and OpenCV reads of paths containing Chinese characters.

## Command

```powershell
python scripts/analyze_media.py --source "C:\path\to\media" --output "D:\path\to\analysis" --ffmpeg "C:\path\ffmpeg.exe" --ffprobe "C:\path\ffprobe.exe"
```

## Output Contract

- `inventory.json`: complete machine-readable inventory.
- `metadata/<asset-id>/metadata.json`: one record per source file.
- `contact_sheets/<asset-id>.jpg`: four representative frames per video.
- For editing decisions, run `scripts/generate_detailed_contact_sheets.py` and inspect all timestamped 12-frame sheets.
- No source file mutations.

Read `references/metadata-schema.md` before editing semantic fields.

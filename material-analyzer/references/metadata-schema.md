# Metadata schema

Each asset record must contain:

```json
{
  "asset_id": "stable filename-based identifier",
  "source_path": "absolute original path",
  "filename": "original filename",
  "media_type": "video|image|audio",
  "sha256": "content checksum",
  "technical": {
    "size_bytes": 0,
    "duration_seconds": null,
    "width": null,
    "height": null,
    "orientation": "portrait|landscape|square|unknown",
    "video_codec": null,
    "audio_codec": null,
    "has_audio": false
  },
  "observed_content": [],
  "emotion": [],
  "recommended_uses": [],
  "suitable_videos": [],
  "suitable_positions": [],
  "privacy_risks": [],
  "analysis_status": "technical-only|reviewed",
  "analysis_notes": ""
}
```

Use only observable descriptions in `observed_content`. Put interpretation in `emotion` or `analysis_notes`. Never infer a precise location, identity, or event without visible or file-based evidence.


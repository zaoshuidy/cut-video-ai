#!/usr/bin/env python3
"""Create read-only media inventory, per-asset metadata, and video contact sheets."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".flac"}


def run_json(command: list[str]) -> dict:
    result = subprocess.run(command, check=True, capture_output=True, text=True, encoding="utf-8")
    return json.loads(result.stdout)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def probe(path: Path, ffprobe: str) -> dict:
    return run_json([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])


def media_type(path: Path) -> str | None:
    suffix = path.suffix.lower()
    if suffix in VIDEO_EXTENSIONS:
        return "video"
    if suffix in IMAGE_EXTENSIONS:
        return "image"
    if suffix in AUDIO_EXTENSIONS:
        return "audio"
    return None


def orientation(width: int | None, height: int | None) -> str:
    if not width or not height:
        return "unknown"
    if width == height:
        return "square"
    return "portrait" if height > width else "landscape"


def technical_metadata(path: Path, probe_data: dict) -> dict:
    streams = probe_data.get("streams", [])
    video = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})
    duration_raw = probe_data.get("format", {}).get("duration") or video.get("duration")
    duration = round(float(duration_raw), 3) if duration_raw else None
    width, height = video.get("width"), video.get("height")
    return {
        "size_bytes": path.stat().st_size,
        "duration_seconds": duration,
        "width": width,
        "height": height,
        "orientation": orientation(width, height),
        "video_codec": video.get("codec_name"),
        "audio_codec": audio.get("codec_name"),
        "has_audio": bool(audio),
    }


def extract_contact_sheet(path: Path, output: Path, ffmpeg: str, duration: float | None) -> None:
    if not duration or duration <= 0:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    interval = max(duration / 4.0, 0.1)
    filter_graph = f"fps=1/{interval},scale=360:-2,tile=2x2:padding=4:margin=4"
    subprocess.run(
        [ffmpeg, "-y", "-v", "error", "-i", str(path), "-vf", filter_graph, "-frames:v", "1", str(output)],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ffmpeg", required=True)
    parser.add_argument("--ffprobe", required=True)
    args = parser.parse_args()

    source = args.source.resolve()
    output = args.output.resolve()
    if not source.is_dir():
        raise SystemExit(f"Source directory does not exist: {source}")
    output.mkdir(parents=True, exist_ok=True)

    inventory = []
    for path in sorted(item for item in source.rglob("*") if item.is_file() and media_type(item)):
        kind = media_type(path)
        checksum = sha256(path)
        asset_id = f"{path.stem}-{checksum[:8]}"
        probe_data = probe(path, args.ffprobe)
        technical = technical_metadata(path, probe_data)
        record = {
            "asset_id": asset_id,
            "source_path": str(path.resolve()),
            "filename": path.name,
            "media_type": kind,
            "sha256": checksum,
            "technical": technical,
            "observed_content": [],
            "emotion": [],
            "recommended_uses": [],
            "suitable_videos": [],
            "suitable_positions": [],
            "privacy_risks": [],
            "analysis_status": "technical-only",
            "analysis_notes": "",
        }
        if kind == "video":
            contact_sheet = output / "contact_sheets" / f"{asset_id}.jpg"
            extract_contact_sheet(path, contact_sheet, args.ffmpeg, technical["duration_seconds"])
            record["contact_sheet"] = str(contact_sheet)
        metadata_dir = output / "metadata" / asset_id
        metadata_dir.mkdir(parents=True, exist_ok=True)
        (metadata_dir / "metadata.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        inventory.append(record)

    (output / "inventory.json").write_text(
        json.dumps({"source_root": str(source), "asset_count": len(inventory), "assets": inventory}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"asset_count": len(inventory), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

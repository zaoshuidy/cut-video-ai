#!/usr/bin/env python3
"""Generate timestamped 12-frame contact sheets for detailed video review."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


def timestamp(seconds: float) -> str:
    minutes = int(seconds // 60)
    remaining = seconds - minutes * 60
    return f"{minutes:02d}:{remaining:05.2f}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--ffmpeg", required=True)
    args = parser.parse_args()

    inventory = json.loads(args.inventory.resolve().read_text(encoding="utf-8"))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    generated = 0

    for asset in inventory["assets"]:
        if asset["media_type"] != "video":
            continue
        duration = asset["technical"]["duration_seconds"]
        if not duration:
            continue
        positions = [duration * (index + 0.5) / 12 for index in range(12)]
        frames: list[tuple[Image.Image, float]] = []
        with tempfile.TemporaryDirectory() as temp_dir:
            for index, position in enumerate(positions):
                frame_path = Path(temp_dir) / f"frame-{index:02d}.jpg"
                subprocess.run(
                    [
                        args.ffmpeg,
                        "-y",
                        "-v",
                        "error",
                        "-ss",
                        f"{position:.3f}",
                        "-i",
                        asset["source_path"],
                        "-frames:v",
                        "1",
                        "-vf",
                        "scale=320:-2",
                        str(frame_path),
                    ],
                    check=True,
                )
                frames.append((Image.open(frame_path).convert("RGB").copy(), position))

        tile_width = 320
        label_height = 24
        tile_height = max(frame.height for frame, _ in frames) + label_height
        sheet = Image.new("RGB", (tile_width * 4, tile_height * 3), "#111111")
        draw = ImageDraw.Draw(sheet)
        for index, (frame, position) in enumerate(frames):
            x = (index % 4) * tile_width
            y = (index // 4) * tile_height
            sheet.paste(frame, (x, y + label_height))
            draw.text((x + 6, y + 5), timestamp(position), fill="white")
        destination = output / f"{asset['asset_id']}-12up.jpg"
        sheet.save(destination, quality=88)
        generated += 1

    print(json.dumps({"generated": generated, "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()


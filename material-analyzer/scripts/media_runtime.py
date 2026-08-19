"""Windows-safe runtime helpers for local Creator OS media scripts."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


def find_binary(name: str) -> str:
    env_name = f"{name.upper()}_BINARY"
    configured = os.environ.get(env_name)
    if configured and Path(configured).is_file():
        return configured
    discovered = shutil.which(name)
    if discovered:
        return discovered
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        matches = sorted((Path(local_app_data) / "Microsoft" / "WinGet" / "Packages").glob(f"**/{name}.exe"))
        if matches:
            return str(matches[0])
    raise FileNotFoundError(f"{name} was not found")


def configure_pydub() -> None:
    from pydub import AudioSegment

    AudioSegment.converter = find_binary("ffmpeg")
    AudioSegment.ffprobe = find_binary("ffprobe")


def read_image_unicode(path: str | Path):
    import cv2
    import numpy as np

    data = np.fromfile(str(path), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError(f"OpenCV could not decode image: {path}")
    return image


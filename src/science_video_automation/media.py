"""Media probing and FFmpeg availability helpers."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class MediaToolError(RuntimeError):
    """Raised when FFmpeg tooling is missing or a media operation fails."""


def require_ffmpeg() -> tuple[str, str]:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise MediaToolError(
            "FFmpeg and FFprobe are required. Install FFmpeg and ensure both commands are on PATH."
        )
    return ffmpeg, ffprobe


def probe_media(path: str | Path) -> dict[str, Any]:
    """Return FFprobe metadata for an audio or video file."""
    _, ffprobe = require_ffmpeg()
    media_path = Path(path).expanduser().resolve()
    if not media_path.is_file():
        raise FileNotFoundError(f"Media file not found: {media_path}")
    command = [
        ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(media_path)
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise MediaToolError(result.stderr.strip() or "FFprobe failed.")
    return json.loads(result.stdout)


def media_duration(metadata: dict[str, Any]) -> float:
    """Extract duration in seconds from FFprobe metadata."""
    value = metadata.get("format", {}).get("duration")
    if value is None:
        durations = [s.get("duration") for s in metadata.get("streams", []) if s.get("duration")]
        if not durations:
            raise MediaToolError("Could not determine media duration.")
        value = max(float(item) for item in durations)
    return float(value)

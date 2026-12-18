"""FFmpeg-based renderer for narrated videos with image-based scenes."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .config import ProjectConfig, Scene
from .media import MediaToolError, media_duration, probe_media, require_ffmpeg

FORMATS = {
    "youtube": (1920, 1080),
    "shorts": (1080, 1920),
}


def _scene_duration(scene: Scene, narration_duration: float, index: int, scenes: list[Scene]) -> float:
    if scene.duration is not None:
        return scene.duration
    if scene.narration_start is not None and scene.narration_end is not None:
        return scene.narration_end - scene.narration_start
    # If no timings are supplied, divide the narration evenly across scenes.
    return narration_duration / len(scenes)


def render_video(config: ProjectConfig, root: Path, output_format: str) -> Path:
    """Render one format. Each scene currently uses a still image as its visual."""
    if output_format not in FORMATS:
        raise ValueError(f"Unknown output format: {output_format}")
    ffmpeg, _ = require_ffmpeg()
    narration = (root / config.narration).resolve()
    narration_duration = media_duration(probe_media(narration))
    width, height = FORMATS[output_format]
    output_dir = (root / config.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_title = "".join(c.lower() if c.isalnum() else "-" for c in config.title).strip("-") or "video"
    output = output_dir / f"{safe_title}-{output_format}.mp4"

    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    input_index = 0

    for scene_index, scene in enumerate(config.scenes):
        visual_path = (root / scene.visual).resolve()
        duration = _scene_duration(scene, narration_duration, scene_index, config.scenes)
        command += ["-loop", "1", "-t", f"{duration:.3f}", "-i", str(visual_path)]
        filter_parts.append(
            f"[{input_index}:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps={config.fps},format=yuv420p,"
            f"setpts=PTS-STARTPTS[v{scene_index}]"
        )
        concat_inputs.append(f"[v{scene_index}]")
        input_index += 1

    narration_index = input_index
    command += ["-i", str(narration)]
    input_index += 1

    if config.music:
        music_path = (root / config.music).resolve()
        music_index = input_index
        command += ["-stream_loop", "-1", "-i", str(music_path)]
        filter_parts.append(
            f"[{music_index}:a]volume={config.music_volume},atrim=duration={narration_duration:.3f},"
            f"asetpts=PTS-STARTPTS[music]"
        )
        filter_parts.append(f"[{narration_index}:a][music]amix=inputs=2:duration=first:dropout_transition=2[aout]")
        audio_map = "[aout]"
    else:
        audio_map = f"{narration_index}:a"

    filter_parts.append(
        f"{''.join(concat_inputs)}concat=n={len(config.scenes)}:v=1:a=0[vout]"
    )
    command += [
        "-filter_complex", ";".join(filter_parts),
        "-map", "[vout]", "-map", audio_map,
        "-t", f"{narration_duration:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        raise MediaToolError(result.stderr.strip() or "FFmpeg rendering failed.")
    return output

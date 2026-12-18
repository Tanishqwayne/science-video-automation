# Science Video Automation (SVA)

A modular Python project for assembling narrated educational videos from a voice track, scene visuals, and optional background music. The initial version focuses on a dependable media pipeline: project configuration, asset validation, media inspection, and FFmpeg rendering to landscape and vertical formats.

> **Project status:** early MVP / active development. The renderer currently supports still-image scenes. AI-generated scene planning, subtitle generation, motion graphics, and video-clip scenes are planned extensions, not implemented features.

## What it does today

- Reads a YAML project file with narration, scene images, optional music, and output formats.
- Validates referenced files and scene timing before expensive work begins.
- Inspects narration metadata using FFprobe.
- Renders a landscape 1920×1080 video (`youtube`) and/or vertical 1080×1920 video (`shorts`).
- Uses one shared scene list for both output formats.
- Mixes optional background music under narration at a configurable volume.

## Requirements

- Python 3.10+
- FFmpeg and FFprobe installed and available on `PATH`
- A narration audio file (MP3, WAV, or another FFmpeg-supported format)
- One still image per scene (JPEG, PNG, or another FFmpeg-supported image format)

## Install

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Install FFmpeg separately and verify:

```bash
ffmpeg -version
ffprobe -version
```

## Create a project

```bash
sva init my-video
```

Put your narration at `my-video/assets/narration.mp3`, add scene images under `my-video/assets/visuals/`, and edit `my-video/project.yaml`.

Example:

```yaml
title: "What If Earth Lost Its Atmosphere?"
narration: "assets/narration.mp3"
music: "assets/music.mp3" # optional
music_volume: 0.10
output_dir: "outputs"
formats: [youtube, shorts]
fps: 30
scenes:
  - title: "Opening"
    visual: "assets/visuals/01-opening.jpg"
    narration_start: 0
    narration_end: 20
  - title: "The atmosphere disappears"
    visual: "assets/visuals/02-atmosphere.jpg"
    narration_start: 20
    narration_end: 45
```

Scene timing can be provided with `narration_start` and `narration_end`. If timing is omitted, the narration duration is divided evenly across scenes. Explicit `duration` can also be used for a scene, but the complete video is trimmed to the narration duration.

## Commands

```bash
sva validate my-video/project.yaml
sva probe my-video/project.yaml
sva render my-video/project.yaml
```

Rendered MP4 files are written to the configured output directory.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Current limitations

- Scene visuals are still images; animated graphics and video clips are not supported yet.
- The current renderer uses simple scale-and-crop framing. Review vertical crops before publishing.
- It does not generate subtitles, transitions, voiceovers, or AI animation prompts yet.
- The initial renderer targets a practical first cut, not broadcast-grade color, loudness, or accessibility compliance.

## Roadmap

1. Add audio silence detection and automatic scene timing suggestions.
2. Add subtitle generation from approved transcripts and word/phrase timestamps.
3. Add animated scene support and reusable motion-graphics templates.
4. Add a scene manifest that can be generated or edited with an LLM.
5. Add preview renders, render caching, structured logs, and resumable jobs.
6. Add platform-specific safe areas and quality checks for vertical crops.
7. Add a small API/UI layer for managing multiple video projects.

## License

MIT. See [LICENSE](LICENSE).

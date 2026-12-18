"""Project configuration loading and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass(slots=True)
class Scene:
    title: str
    visual: str
    duration: float | None = None
    narration_start: float | None = None
    narration_end: float | None = None

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Scene":
        return cls(
            title=str(raw.get("title", "Untitled scene")),
            visual=str(raw["visual"]),
            duration=float(raw["duration"]) if raw.get("duration") is not None else None,
            narration_start=(float(raw["narration_start"]) if raw.get("narration_start") is not None else None),
            narration_end=(float(raw["narration_end"]) if raw.get("narration_end") is not None else None),
        )


@dataclass(slots=True)
class ProjectConfig:
    title: str
    narration: str
    scenes: list[Scene]
    music: str | None = None
    music_volume: float = 0.12
    output_dir: str = "outputs"
    formats: list[str] = field(default_factory=lambda: ["youtube"])
    fps: int = 30

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ProjectConfig":
        if not isinstance(raw, dict):
            raise ValueError("The project file must contain a YAML mapping.")
        scenes_raw = raw.get("scenes", [])
        if not isinstance(scenes_raw, list):
            raise ValueError("'scenes' must be a list.")
        return cls(
            title=str(raw.get("title", "Untitled project")),
            narration=str(raw["narration"]),
            scenes=[Scene.from_dict(item) for item in scenes_raw],
            music=str(raw["music"]) if raw.get("music") else None,
            music_volume=float(raw.get("music_volume", 0.12)),
            output_dir=str(raw.get("output_dir", "outputs")),
            formats=list(raw.get("formats", ["youtube"])),
            fps=int(raw.get("fps", 30)),
        )


def load_project(path: str | Path) -> tuple[ProjectConfig, Path]:
    """Load YAML config and return it with its resolved project directory."""
    config_path = Path(path).expanduser().resolve()
    if not config_path.is_file():
        raise FileNotFoundError(f"Project file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as stream:
        raw = yaml.safe_load(stream)
    config = ProjectConfig.from_dict(raw)
    return config, config_path.parent

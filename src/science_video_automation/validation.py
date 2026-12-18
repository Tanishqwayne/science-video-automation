"""Project validation, kept separate from rendering for fast feedback."""

from __future__ import annotations

from pathlib import Path

from .config import ProjectConfig

SUPPORTED_FORMATS = {"youtube", "shorts"}


def validate_project(config: ProjectConfig, root: Path) -> list[str]:
    errors: list[str] = []
    if not config.title.strip():
        errors.append("Project title cannot be empty.")
    narration = (root / config.narration).resolve()
    if not narration.is_file():
        errors.append(f"Narration file does not exist: {narration}")
    if not config.scenes:
        errors.append("Add at least one scene to the project.")
    for index, scene in enumerate(config.scenes, start=1):
        visual = (root / scene.visual).resolve()
        if not visual.is_file():
            errors.append(f"Scene {index} visual does not exist: {visual}")
        if scene.duration is not None and scene.duration <= 0:
            errors.append(f"Scene {index} duration must be greater than zero.")
        if (scene.narration_start is None) != (scene.narration_end is None):
            errors.append(f"Scene {index} must provide both narration_start and narration_end.")
        if scene.narration_start is not None:
            if scene.narration_start < 0 or scene.narration_end <= scene.narration_start:
                errors.append(f"Scene {index} narration timing is invalid.")
    unknown = set(config.formats) - SUPPORTED_FORMATS
    if unknown:
        errors.append(f"Unsupported output format(s): {', '.join(sorted(unknown))}.")
    if not config.formats:
        errors.append("Choose at least one output format.")
    if not 0 <= config.music_volume <= 1:
        errors.append("music_volume must be between 0 and 1.")
    if config.music and not (root / config.music).resolve().is_file():
        errors.append(f"Music file does not exist: {(root / config.music).resolve()}")
    if config.fps < 1 or config.fps > 120:
        errors.append("fps must be between 1 and 120.")
    return errors

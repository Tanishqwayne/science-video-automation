from pathlib import Path

from science_video_automation.config import ProjectConfig, Scene
from science_video_automation.validation import validate_project


def test_validation_reports_missing_assets(tmp_path: Path):
    config = ProjectConfig(
        title="Test",
        narration="voice.mp3",
        scenes=[Scene(title="Scene 1", visual="missing.jpg")],
    )
    errors = validate_project(config, tmp_path)
    assert any("Narration file does not exist" in error for error in errors)
    assert any("Scene 1 visual does not exist" in error for error in errors)


def test_validation_accepts_existing_assets(tmp_path: Path):
    (tmp_path / "voice.mp3").write_bytes(b"audio")
    (tmp_path / "scene.jpg").write_bytes(b"image")
    config = ProjectConfig(
        title="Test",
        narration="voice.mp3",
        scenes=[Scene(title="Scene 1", visual="scene.jpg")],
    )
    assert validate_project(config, tmp_path) == []


def test_validation_rejects_bad_scene_timing(tmp_path: Path):
    (tmp_path / "voice.mp3").write_bytes(b"audio")
    (tmp_path / "scene.jpg").write_bytes(b"image")
    config = ProjectConfig(
        title="Test",
        narration="voice.mp3",
        scenes=[Scene(title="Scene 1", visual="scene.jpg", narration_start=8, narration_end=3)],
    )
    assert any("narration timing is invalid" in error for error in validate_project(config, tmp_path))

"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import load_project
from .media import media_duration, probe_media
from .render import render_video
from .validation import validate_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sva", description="Science Video Automation")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="Create a starter project file")
    init_parser.add_argument("directory", nargs="?", default="science-video-project")

    for name, help_text in [
        ("validate", "Validate a project and all referenced assets"),
        ("probe", "Show media metadata for the narration file"),
        ("render", "Render the configured output formats"),
    ]:
        command_parser = subparsers.add_parser(name, help=help_text)
        command_parser.add_argument("project", help="Path to project.yaml")
    return parser


def _init_project(directory: str) -> int:
    root = Path(directory).expanduser().resolve()
    (root / "assets" / "visuals").mkdir(parents=True, exist_ok=True)
    (root / "outputs").mkdir(exist_ok=True)
    sample = '''# Paths are relative to this file. Add your own narration and scene images.\ntitle: "What If Earth Lost Its Atmosphere?"\nnarration: "assets/narration.mp3"\n# Optional background music; keep it quieter than narration.\n# music: "assets/music.mp3"\nmusic_volume: 0.10\noutput_dir: "outputs"\nformats: [youtube, shorts]\nfps: 30\nscenes:\n  - title: "Opening"\n    visual: "assets/visuals/01-opening.jpg"\n    narration_start: 0\n    narration_end: 20\n  - title: "The atmosphere disappears"\n    visual: "assets/visuals/02-atmosphere.jpg"\n    narration_start: 20\n    narration_end: 45\n'''
    project_file = root / "project.yaml"
    if project_file.exists():
        print(f"Refusing to overwrite existing file: {project_file}", file=sys.stderr)
        return 2
    project_file.write_text(sample, encoding="utf-8")
    print(f"Created starter project: {project_file}")
    print("Next: add narration and scene images, then run: sva validate project.yaml")
    return 0


def main() -> None:
    args = build_parser().parse_args()
    try:
        if args.command == "init":
            raise SystemExit(_init_project(args.directory))
        config, root = load_project(args.project)
        if args.command == "validate":
            errors = validate_project(config, root)
            if errors:
                print("Project validation failed:")
                for error in errors:
                    print(f"  - {error}")
                raise SystemExit(1)
            print(f"Project '{config.title}' is valid.")
        elif args.command == "probe":
            path = (root / config.narration).resolve()
            metadata = probe_media(path)
            print(json.dumps({"file": str(path), "duration_seconds": round(media_duration(metadata), 3), "metadata": metadata}, indent=2))
        elif args.command == "render":
            errors = validate_project(config, root)
            if errors:
                raise ValueError("Project validation failed:\n" + "\n".join(f"- {e}" for e in errors))
            for output_format in config.formats:
                output = render_video(config, root, output_format)
                print(f"Rendered: {output}")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()

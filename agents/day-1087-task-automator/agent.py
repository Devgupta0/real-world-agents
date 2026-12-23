#!/usr/bin/env python3
"""
Task Automator: Organize files in a directory by their extensions.

Usage:
  python task_automator.py [-h] [--dry-run] [--target TARGET] source_dir

Positional arguments:
  source_dir            Directory containing files to organize.

Optional arguments:
  -h, --help            Show this help message and exit.
  --dry-run             Show what would be done without making changes.
  --target TARGET       Destination root directory (default: same as source_dir).

Environment variables:
  FILE_TYPE_MAP         JSON string mapping file extensions (without dot) to
                        subdirectory names. Example:
                        '{"pdf": "Documents", "jpg": "Images"}'
                        If not set, a built‑in default map is used.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

DEFAULT_MAP = {
    "pdf": "Documents",
    "doc": "Documents",
    "docx": "Documents",
    "xls": "Spreadsheets",
    "xlsx": "Spreadsheets",
    "csv": "Spreadsheets",
    "jpg": "Images",
    "jpeg": "Images",
    "png": "Images",
    "gif": "Images",
    "mp4": "Videos",
    "mov": "Videos",
    "avi": "Videos",
    "mp3": "Audio",
    "wav": "Audio",
    "zip": "Archives",
    "tar": "Archives",
    "gz": "Archives",
    "txt": "Text",
}


def load_type_map():
    """Load extension → folder mapping from FILE_TYPE_MAP env variable."""
    env = os.getenv("FILE_TYPE_MAP")
    if not env:
        return DEFAULT_MAP
    try:
        mapping = json.loads(env)
        if not isinstance(mapping, dict):
            raise ValueError("Mapping must be a JSON object.")
        # Normalise keys to lower case strings
        return {str(k).lower(): str(v) for k, v in mapping.items()}
    except json.JSONDecodeError as exc:
        sys.stderr.write(f"Error parsing FILE_TYPE_MAP: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        sys.stderr.write(f"Invalid FILE_TYPE_MAP value: {exc}\n")
        sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Organize files in a directory by extension."
    )
    parser.add_argument(
        "source_dir",
        type=Path,
        help="Directory containing files to organize.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Destination root directory (default: same as source_dir).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without moving any files.",
    )
    return parser.parse_args()


def safe_move(src: Path, dst: Path, dry_run: bool):
    """Move src to dst, creating parent directories as needed."""
    if dry_run:
        print(f"[DRY RUN] Would move: {src} -> {dst}")
        return

    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(src), str(dst))
        print(f"Moved: {src} -> {dst}")
    except Exception as exc:
        sys.stderr.write(f"Failed to move {src} -> {dst}: {exc}\n")


def main():
    args = parse_args()

    source = args.source_dir.resolve()
    if not source.is_dir():
        sys.stderr.write(f"Source directory does not exist or is not a directory: {source}\n")
        sys.exit(1)

    target_root = (args.target or source).resolve()
    if not target_root.is_dir():
        sys.stderr.write(f"Target directory does not exist or is not a directory: {target_root}\n")
        sys.exit(1)

    type_map = load_type_map()

    try:
        entries = list(source.iterdir())
    except PermissionError as exc:
        sys.stderr.write(f"Permission error accessing {source}: {exc}\n")
        sys.exit(1)

    if not entries:
        print(f"No items found in {source}. Nothing to do.")
        return

    for entry in entries:
        if entry.is_dir():
            # Skip already organized folders (those that match any target name)
            continue
        ext = entry.suffix.lower().lstrip(".")
        if not ext:
            folder_name = "Misc"
        else:
            folder_name = type_map.get(ext, "Misc")
        destination = target_root / folder_name / entry.name
        if destination.samefile(entry):
            # Already in correct place
            continue
        safe_move(entry, destination, args.dry_run)


if __name__ == "__main__":
    main()
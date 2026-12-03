#!/usr/bin/env python3
"""
Task Automator: Organize files in a directory by moving them into subfolders
based on their file extensions.

Usage:
  python task_automator.py [--source DIR] [--dest DIR] [--dry-run]

Options:
  --source DIR   Directory to scan for files (default: ~/Downloads).
  --dest DIR     Destination root directory (default: same as source).
  --dry-run      Show what would be done without making any changes.
  -h, --help     Show this help message and exit.

The script uses a simple extension-to-folder mapping, which can be
overridden by setting the environment variable TASK_AUTOMATOR_MAPPING to
a JSON object, e.g.:

    export TASK_AUTOMATOR_MAPPING='{"pdf": "Documents", "jpg": "Images"}'

If the destination subfolder does not exist, it will be created.
Errors (e.g., permission issues) are reported but do not abort the whole
process.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

DEFAULT_MAPPING = {
    "pdf": "Documents",
    "doc": "Documents",
    "docx": "Documents",
    "txt": "Documents",
    "xls": "Spreadsheets",
    "xlsx": "Spreadsheets",
    "csv": "Spreadsheets",
    "png": "Images",
    "jpg": "Images",
    "jpeg": "Images",
    "gif": "Images",
    "mp3": "Music",
    "wav": "Music",
    "mp4": "Videos",
    "mov": "Videos",
    "zip": "Archives",
    "rar": "Archives",
    "7z": "Archives",
}


def load_mapping() -> dict:
    """Load extension->folder mapping from env var or fall back to default."""
    env = os.getenv("TASK_AUTOMATOR_MAPPING")
    if not env:
        return DEFAULT_MAPPING
    try:
        mapping = json.loads(env)
        if not isinstance(mapping, dict):
            raise ValueError
        # Normalise keys to lower case strings
        return {str(k).lower(): str(v) for k, v in mapping.items()}
    except Exception as exc:
        print(f"Warning: Invalid TASK_AUTOMATOR_MAPPING value ({exc}); using default mapping.", file=sys.stderr)
        return DEFAULT_MAPPING


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files by moving them into folders according to extension."
    )
    default_source = Path.home() / "Downloads"
    parser.add_argument(
        "--source",
        type=Path,
        default=default_source,
        help=f"Directory to scan (default: {default_source})",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=None,
        help="Destination root directory (default: same as source)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without performing them",
    )
    return parser.parse_args()


def move_file(src_path: Path, dest_root: Path, folder_name: str, dry_run: bool) -> None:
    """Move a single file into the appropriate folder."""
    target_dir = dest_root / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)
    dest_path = target_dir / src_path.name

    if dest_path.exists():
        print(f"Skipping '{src_path}': target already exists at '{dest_path}'.")
        return

    if dry_run:
        print(f"[DRY RUN] Would move: '{src_path}' -> '{dest_path}'")
    else:
        try:
            shutil.move(str(src_path), str(dest_path))
            print(f"Moved: '{src_path}' -> '{dest_path}'")
        except Exception as exc:
            print(f"Error moving '{src_path}' to '{dest_path}': {exc}", file=sys.stderr)


def organize(source: Path, dest: Path, mapping: dict, dry_run: bool) -> None:
    """Walk through source directory and move files according to mapping."""
    if not source.is_dir():
        print(f"Error: Source directory '{source}' does not exist or is not a directory.", file=sys.stderr)
        sys.exit(1)

    dest = dest or source

    for entry in source.iterdir():
        if entry.is_file():
            ext = entry.suffix.lower().lstrip(".")
            if not ext:
                continue  # skip files without extension
            folder = mapping.get(ext)
            if folder:
                move_file(entry, dest, folder, dry_run)
            else:
                # Optionally, you could place unknown extensions in an "Other" folder
                # For now we just ignore them.
                pass
        else:
            # Skip subdirectories; only top-level files are processed.
            continue


def main() -> None:
    args = parse_args()
    mapping = load_mapping()
    organize(
        source=args.source.resolve(),
        dest=args.dest.resolve() if args.dest else None,
        mapping=mapping,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
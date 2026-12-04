#!/usr/bin/env python3
"""
Task Automator: Organize files in a directory by type.

Usage:
  python task_automator.py [-h] [--dry-run] [--target TARGET] source

Positional arguments:
  source                Path to the directory whose contents will be organized.

Optional arguments:
  -h, --help            Show this help message and exit.
  --dry-run             Show what would be done without making any changes.
  --target TARGET       Destination root for organized files (default: same as source).

The script classifies files by their extensions into categories such as
Images, Documents, Audio, Video, Archives, Scripts, and Others, moving each
file into a corresponding subfolder. Errors are reported but do not stop
the whole process.
"""

import argparse
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

# Mapping of file extensions (lowercase, without dot) to categories
EXTENSION_MAP = {
    # Images
    "jpg": "Images", "jpeg": "Images", "png": "Images", "gif": "Images",
    "bmp": "Images", "tiff": "Images", "svg": "Images", "webp": "Images",
    # Documents
    "pdf": "Documents", "doc": "Documents", "docx": "Documents",
    "xls": "Documents", "xlsx": "Documents", "ppt": "Documents", "pptx": "Documents",
    "txt": "Documents", "rtf": "Documents", "odt": "Documents",
    # Audio
    "mp3": "Audio", "wav": "Audio", "flac": "Audio", "aac": "Audio",
    "ogg": "Audio", "m4a": "Audio",
    # Video
    "mp4": "Video", "mov": "Video", "avi": "Video", "mkv": "Video",
    "webm": "Video", "flv": "Video",
    # Archives
    "zip": "Archives", "tar": "Archives", "gz": "Archives", "bz2": "Archives",
    "rar": "Archives", "7z": "Archives", "xz": "Archives",
    # Scripts / Code
    "py": "Scripts", "js": "Scripts", "sh": "Scripts", "bat": "Scripts",
    "rb": "Scripts", "php": "Scripts", "go": "Scripts", "java": "Scripts",
    "c": "Scripts", "cpp": "Scripts", "cs": "Scripts",
}

def categorize_file(file_path: Path) -> str:
    """Return the category for a given file based on its extension."""
    ext = file_path.suffix.lower().lstrip('.')
    return EXTENSION_MAP.get(ext, "Others")

def organize_directory(source: Path, target: Path, dry_run: bool) -> None:
    """
    Move files from source into categorized subfolders under target.
    If dry_run is True, only print actions.
    """
    if not source.is_dir():
        raise NotADirectoryError(f"Source path '{source}' is not a directory.")

    # Ensure target exists
    target.mkdir(parents=True, exist_ok=True)

    moved = defaultdict(list)
    errors = []

    for entry in source.iterdir():
        # Skip directories (including already organized ones)
        if entry.is_dir():
            continue

        try:
            category = categorize_file(entry)
            dest_dir = target / category
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = dest_dir / entry.name

            if dry_run:
                print(f"[DRY-RUN] Would move: {entry} -> {dest_path}")
            else:
                # Resolve naming conflict by appending a counter
                counter = 1
                while dest_path.exists():
                    stem = entry.stem
                    suffix = entry.suffix
                    dest_path = dest_dir / f"{stem}_{counter}{suffix}"
                    counter += 1
                shutil.move(str(entry), str(dest_path))
                print(f"Moved: {entry} -> {dest_path}")

            moved[category].append(entry.name)
        except Exception as e:
            errors.append((entry, str(e)))
            print(f"Error processing '{entry}': {e}", file=sys.stderr)

    # Summary
    print("\nSummary:")
    for cat, files in moved.items():
        print(f"  {cat}: {len(files)} file(s)")

    if errors:
        print("\nErrors encountered:", file=sys.stderr)
        for entry, msg in errors:
            print(f"  {entry}: {msg}", file=sys.stderr)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files in a directory by type."
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Path to the directory whose contents will be organized."
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Destination root for organized files (default: same as source)."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making any changes."
    )
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    source = args.source.resolve()
    target = args.target.resolve() if args.target else source

    try:
        organize_directory(source, target, args.dry_run)
    except Exception as exc:
        print(f"Fatal error: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
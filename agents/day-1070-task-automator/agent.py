#!/usr/bin/env python3
"""
Task Automator: Organize files in a folder automatically.

Usage:
  python task_automator.py [-h] [--source DIR] [--dest DIR] [--dry-run] [--remove-empty]

Options:
  -h, --help           Show this help message and exit.
  --source DIR         Directory containing the files to organize (default: ~/Downloads).
  --dest DIR           Base directory where organized subfolders will be created
                       (default: same as source).
  --dry-run            Show what would be done without moving any files.
  --remove-empty       Delete empty subfolders in the source after moving.

The script classifies files by extension and moves them into subfolders
(e.g., images, documents, archives, etc.). It uses only the Python standard
library and handles errors gracefully.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List

# Mapping of extensions to target subfolder names
EXTENSION_MAP: Dict[str, str] = {
    # Images
    ".png": "Images",
    ".jpg": "Images",
    ".jpeg": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    ".heic": "Images",
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".odt": "Documents",
    ".rtf": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    # Archives
    ".zip": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".bz2": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    # Audio
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".aac": "Audio",
    ".m4a": "Audio",
    # Video
    ".mp4": "Video",
    ".mov": "Video",
    ".avi": "Video",
    ".mkv": "Video",
    ".wmv": "Video",
    # Others (fallback)
}

def classify_file(file_path: Path) -> str:
    """Return the target subfolder name for a given file based on its extension."""
    ext = file_path.suffix.lower()
    return EXTENSION_MAP.get(ext, "Others")

def move_file(src: Path, dest_dir: Path, dry_run: bool) -> None:
    """Move a file to dest_dir, creating the directory if needed."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dry_run:
        print(f"[DRY RUN] Would move: {src} -> {dest}")
        return
    try:
        shutil.move(str(src), str(dest))
        print(f"Moved: {src} -> {dest}")
    except Exception as e:
        print(f"Error moving {src} to {dest}: {e}", file=sys.stderr)

def remove_empty_dirs(root: Path, dry_run: bool) -> None:
    """Recursively delete empty directories under root."""
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        if not dirnames and not filenames:
            empty_dir = Path(dirpath)
            if dry_run:
                print(f"[DRY RUN] Would remove empty directory: {empty_dir}")
            else:
                try:
                    empty_dir.rmdir()
                    print(f"Removed empty directory: {empty_dir}")
                except Exception as e:
                    print(f"Failed to remove {empty_dir}: {e}", file=sys.stderr)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files in a folder by moving them into type‑based subfolders."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path.home() / "Downloads",
        help="Directory containing the files to organize (default: ~/Downloads).",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        help="Base directory where organized subfolders will be created (default: same as source).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving any files.",
    )
    parser.add_argument(
        "--remove-empty",
        action="store_true",
        help="Delete empty subfolders in the source after moving.",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()

    source_dir: Path = args.source.expanduser().resolve()
    if not source_dir.is_dir():
        print(f"Source directory does not exist: {source_dir}", file=sys.stderr)
        sys.exit(1)

    dest_base: Path = (args.dest or source_dir).expanduser().resolve()

    try:
        entries: List[Path] = [p for p in source_dir.iterdir() if p.is_file()]
    except Exception as e:
        print(f"Failed to list files in {source_dir}: {e}", file=sys.stderr)
        sys.exit(1)

    if not entries:
        print(f"No files found in {source_dir}. Nothing to do.")
        return

    for file_path in entries:
        target_subfolder = classify_file(file_path)
        target_dir = dest_base / target_subfolder
        move_file(file_path, target_dir, args.dry_run)

    if args.remove_empty:
        remove_empty_dirs(source_dir, args.dry_run)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Task Automator – File Organizer

A tiny command‑line utility that scans a directory and moves each file into a
sub‑directory named after its file extension (e.g. “.pdf” → “pdf/”).  It can
optionally limit processing to files older than a given number of days and can
perform a dry run to show what would happen without touching the filesystem.

Usage:
    python task_automator.py /path/to/target [--days N] [--dry-run]

Environment:
    ARCHIVE_ROOT   Optional base directory where organized files should be
                   placed instead of the source directory.  If not set, files
                   are moved in‑place.

The script uses only the Python standard library.
"""

import argparse
import os
import sys
import shutil
import time
from pathlib import Path
from datetime import datetime, timedelta

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files by extension into subfolders.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Directory to scan and organize.",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=None,
        help="Only process files older than this many days. "
             "If omitted, all files are considered.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving any files.",
    )
    return parser.parse_args()


def is_older_than(file_path: Path, days: int) -> bool:
    """Return True if file's modification time is older than `days`."""
    cutoff = datetime.now() - timedelta(days=days)
    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
    return mtime < cutoff


def organize_files(root: Path, archive_root: Path | None, days: int | None, dry_run: bool) -> None:
    """Move files into extension‑named folders, optionally under an archive root."""
    if not root.is_dir():
        raise NotADirectoryError(f"Target path '{root}' is not a directory.")

    for entry in root.iterdir():
        if entry.is_dir():
            # Skip directories (including previously created extension folders)
            continue
        if not entry.is_file():
            continue

        if days is not None and not is_older_than(entry, days):
            continue

        ext = entry.suffix.lower().lstrip('.')
        if not ext:
            ext = "no_extension"

        # Destination folder
        dest_folder = (archive_root or root) / ext
        dest_folder.mkdir(parents=True, exist_ok=True)

        dest_path = dest_folder / entry.name

        if dest_path.exists():
            # Avoid overwriting: rename with a timestamp
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            dest_path = dest_folder / f"{entry.stem}_{timestamp}{entry.suffix}"

        action = f"Move {entry!s} → {dest_path!s}"
        if dry_run:
            print("[DRY RUN] " + action)
        else:
            try:
                shutil.move(str(entry), str(dest_path))
                print(action)
            except Exception as exc:
                print(f"Error moving {entry}: {exc}", file=sys.stderr)


def main() -> int:
    args = parse_args()

    try:
        archive_root = None
        env_root = os.getenv("ARCHIVE_ROOT")
        if env_root:
            archive_root = Path(env_root).expanduser().resolve()
            if not archive_root.is_dir():
                print(f"Error: ARCHIVE_ROOT '{archive_root}' does not exist or is not a directory.", file=sys.stderr)
                return 1

        organize_files(
            root=args.target.expanduser().resolve(),
            archive_root=archive_root,
            days=args.days,
            dry_run=args.dry_run,
        )
        return 0
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
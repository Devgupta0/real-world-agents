#!/usr/bin/env python3
"""
Task Automator: Clean up a directory by moving files older than a given age.

Usage:
    python task_automator.py /path/to/source /path/to/archive --days 30 [--dry-run]

Positional arguments:
    source_dir      Directory containing files to inspect.
    archive_dir     Directory where old files will be moved.

Optional arguments:
    -h, --help      Show this help message and exit.
    --days DAYS     Minimum age of files to move, in days (default: 30).
    --dry-run       List files that would be moved without performing any changes.
"""

import argparse
import os
import sys
import shutil
import time
from datetime import datetime, timedelta

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Move files older than a specified number of days from a source "
                    "directory to an archive directory.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("source_dir", help="Directory containing files to inspect.")
    parser.add_argument("archive_dir", help="Directory where old files will be moved.")
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Minimum age of files to move, in days.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List files that would be moved without performing any changes.",
    )
    return parser.parse_args()


def validate_directory(path: str, create: bool = False) -> str:
    """Ensure a directory exists and return its absolute path.

    Args:
        path: Path to validate.
        create: If True, create the directory if it does not exist.

    Returns:
        Absolute path of the directory.

    Raises:
        SystemExit: If the directory cannot be accessed or created.
    """
    abs_path = os.path.abspath(path)
    if os.path.isdir(abs_path):
        return abs_path
    if create:
        try:
            os.makedirs(abs_path, exist_ok=True)
            return abs_path
        except OSError as exc:
            print(f"Error: Unable to create directory '{abs_path}': {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"Error: Directory '{abs_path}' does not exist.", file=sys.stderr)
        sys.exit(1)


def find_old_files(source_dir: str, cutoff: datetime) -> list:
    """Return a list of file paths in source_dir older than cutoff."""
    old_files = []
    for entry in os.scandir(source_dir):
        if not entry.is_file():
            continue
        try:
            mtime = datetime.fromtimestamp(entry.stat().st_mtime)
        except OSError as exc:
            print(f"Warning: Cannot access '{entry.path}': {exc}", file=sys.stderr)
            continue
        if mtime < cutoff:
            old_files.append(entry.path)
    return old_files


def move_file(src: str, dst_dir: str, dry_run: bool) -> None:
    """Move src file into dst_dir, preserving the filename."""
    filename = os.path.basename(src)
    dst_path = os.path.join(dst_dir, filename)
    if dry_run:
        print(f"[DRY RUN] Would move: {src} -> {dst_path}")
        return
    try:
        shutil.move(src, dst_path)
        print(f"Moved: {src} -> {dst_path}")
    except (OSError, shutil.Error) as exc:
        print(f"Error moving '{src}' to '{dst_path}': {exc}", file=sys.stderr)


def main() -> None:
    args = parse_args()

    source_dir = validate_directory(args.source_dir)
    archive_dir = validate_directory(args.archive_dir, create=True)

    cutoff_date = datetime.now() - timedelta(days=args.days)
    old_files = find_old_files(source_dir, cutoff_date)

    if not old_files:
        print("No files older than", args.days, "day(s) were found.")
        return

    for file_path in old_files:
        move_file(file_path, archive_dir, args.dry_run)


if __name__ == "__main__":
    main()
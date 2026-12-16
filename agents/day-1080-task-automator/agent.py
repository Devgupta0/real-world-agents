#!/usr/bin/env python3
"""
Task Automator: Clean up old files in a directory.

Usage:
  python task_automator.py --path /tmp/logs --days 30 [--dry-run]

Options:
  --path      Directory to scan for old files (required).
  --days      Delete files older than this many days (required, integer).
  --dry-run   Show what would be deleted without actually removing files.
  -h, --help  Show this help message and exit.

The script removes (or lists, with --dry-run) regular files whose
modification time is older than the specified number of days.
Errors such as missing directories or permission problems are reported
gracefully. No secrets are required; any optional configuration can be
provided via environment variables if needed.
"""

import argparse
import os
import sys
import time
from pathlib import Path
from typing import List


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Delete files older than a given age in a directory."
    )
    parser.add_argument(
        "--path",
        required=True,
        help="Target directory to clean up.",
    )
    parser.add_argument(
        "--days",
        type=int,
        required=True,
        help="Delete files older than this many days.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List files that would be deleted without removing them.",
    )
    return parser.parse_args()


def find_old_files(root: Path, age_seconds: float) -> List[Path]:
    """Return a list of files under *root* older than *age_seconds*."""
    now = time.time()
    old_files = []
    for entry in root.rglob("*"):
        if entry.is_file():
            try:
                mtime = entry.stat().st_mtime
            except OSError as exc:
                print(f"Warning: cannot access {entry}: {exc}", file=sys.stderr)
                continue
            if now - mtime > age_seconds:
                old_files.append(entry)
    return old_files


def delete_files(files: List[Path], dry_run: bool) -> None:
    """Delete each file in *files* unless *dry_run* is True."""
    for file_path in files:
        if dry_run:
            print(f"[DRY RUN] Would delete: {file_path}")
        else:
            try:
                file_path.unlink()
                print(f"Deleted: {file_path}")
            except OSError as exc:
                print(f"Error deleting {file_path}: {exc}", file=sys.stderr)


def main() -> int:
    args = parse_args()

    target_dir = Path(args.path).expanduser().resolve()
    if not target_dir.is_dir():
        print(f"Error: '{target_dir}' is not a directory or does not exist.", file=sys.stderr)
        return 1

    if args.days < 0:
        print("Error: --days must be a non‑negative integer.", file=sys.stderr)
        return 1

    age_seconds = args.days * 86400  # seconds in a day
    old_files = find_old_files(target_dir, age_seconds)

    if not old_files:
        print("No files older than the specified age were found.")
        return 0

    print(f"Found {len(old_files)} file(s) older than {args.days} day(s) in '{target_dir}':")
    delete_files(old_files, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
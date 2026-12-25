#!/usr/bin/env python3
"""
Task Automator: Move old files to an archive directory.

Usage:
  python task_automator.py /path/to/source /path/to/archive [options]

Positional arguments:
  source_dir            Directory containing files to examine.
  archive_dir           Destination directory for files older than the threshold.

Optional arguments:
  -h, --help            Show this help message and exit.
  -d DAYS, --days DAYS  Age threshold in days (default: 30). Files older than
                        this will be moved.
  --dry-run             Show what would be done without moving any files.
  -v, --verbose         Enable verbose output.

The script moves (or copies, in dry‑run mode) files whose last modification
time is older than the specified number of days from *source_dir* to
*archive_dir*. It creates *archive_dir* if it does not exist.

No secrets are hard‑coded; any required API keys should be supplied via
environment variables (not used in this script).
"""

import argparse
import os
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automate moving files older than a given age to an archive directory."
    )
    parser.add_argument(
        "source_dir",
        type=Path,
        help="Directory containing files to examine.",
    )
    parser.add_argument(
        "archive_dir",
        type=Path,
        help="Destination directory for old files.",
    )
    parser.add_argument(
        "-d",
        "--days",
        type=int,
        default=30,
        help="Age threshold in days (default: 30).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without moving any files.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output.",
    )
    return parser.parse_args()


def is_older_than(file_path: Path, cutoff: datetime) -> bool:
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        return mtime < cutoff
    except OSError as exc:
        raise RuntimeError(f"Unable to access '{file_path}': {exc}") from exc


def move_file(src: Path, dst_dir: Path, dry_run: bool, verbose: bool) -> None:
    dst = dst_dir / src.name
    if dry_run:
        print(f"[DRY RUN] Would move: {src} -> {dst}")
        return

    try:
        shutil.move(str(src), str(dst))
        if verbose:
            print(f"Moved: {src} -> {dst}")
    except Exception as exc:
        print(f"Error moving '{src}' to '{dst}': {exc}", file=sys.stderr)


def main() -> int:
    args = parse_args()

    # Validate source directory
    if not args.source_dir.is_dir():
        print(f"Error: source directory '{args.source_dir}' does not exist or is not a directory.", file=sys.stderr)
        return 1

    # Ensure archive directory exists (or create it)
    try:
        args.archive_dir.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        print(f"Error creating archive directory '{args.archive_dir}': {exc}", file=sys.stderr)
        return 1

    cutoff_date = datetime.now() - timedelta(days=args.days)
    if args.verbose:
        print(f"Scanning '{args.source_dir}' for files older than {args.days} days (cutoff: {cutoff_date}).")

    processed = 0
    moved = 0

    for entry in args.source_dir.iterdir():
        if entry.is_file():
            processed += 1
            try:
                if is_older_than(entry, cutoff_date):
                    move_file(entry, args.archive_dir, args.dry_run, args.verbose)
                    moved += 1
                elif args.verbose:
                    print(f"Skipping recent file: {entry}")
            except RuntimeError as exc:
                print(exc, file=sys.stderr)

    if args.verbose or args.dry_run:
        print(f"Processed {processed} file(s); {'would move' if args.dry_run else 'moved'} {moved} file(s).")

    return 0


if __name__ == "__main__":
    sys.exit(main())
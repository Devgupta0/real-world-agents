#!/usr/bin/env python3
"""
Task Automator

A simple utility that removes (or lists) files older than a given number of days
in a specified directory. Useful for cleaning up log files, temporary data,
or any other stale files that accumulate over time.

Usage:
  python task_automator.py --path /var/log --days 30 [--recursive] [--dry-run]

Options:
  --path PATH        Directory to scan (required).
  --days N           Minimum age of files to delete, in days (required).
  --recursive        Scan subdirectories recursively.
  --dry-run          Show which files would be deleted without removing them.
  -h, --help         Show this help message and exit.
"""

import argparse
import os
import sys
import logging
from pathlib import Path
from datetime import datetime, timedelta

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Delete files older than a given age in a directory."
    )
    parser.add_argument(
        "--path",
        required=True,
        help="Target directory to scan."
    )
    parser.add_argument(
        "--days",
        type=int,
        required=True,
        help="Delete files older than this many days."
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Recursively scan subdirectories."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List files that would be deleted without removing them."
    )
    return parser.parse_args()


def get_candidate_files(root: Path, recursive: bool) -> list[Path]:
    """Return a list of files under `root` (recursively if requested)."""
    if recursive:
        return [p for p in root.rglob("*") if p.is_file()]
    else:
        return [p for p in root.iterdir() if p.is_file()]


def is_older_than(file_path: Path, cutoff: datetime) -> bool:
    """Check if file's modification time is older than the cutoff."""
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        return mtime < cutoff
    except OSError as e:
        logging.warning(f"Unable to access '{file_path}': {e}")
        return False


def delete_files(files: list[Path], dry_run: bool) -> int:
    """Delete the given files (or just list them if dry_run). Returns count."""
    removed = 0
    for f in files:
        if dry_run:
            logging.info(f"[DRY-RUN] Would delete: {f}")
        else:
            try:
                f.unlink()
                logging.info(f"Deleted: {f}")
                removed += 1
            except PermissionError:
                logging.error(f"Permission denied: {f}")
            except OSError as e:
                logging.error(f"Failed to delete {f}: {e}")
    return removed


def main() -> None:
    args = parse_args()

    target_dir = Path(args.path).expanduser().resolve()
    if not target_dir.is_dir():
        logging.error(f"The path '{target_dir}' is not a directory or does not exist.")
        sys.exit(1)

    cutoff_date = datetime.now() - timedelta(days=args.days)
    logging.info(f"Scanning {'recursively' if args.recursive else 'non-recursively'} in: {target_dir}")
    logging.info(f"Removing files older than {args.days} day(s) (before {cutoff_date.date()})")

    all_files = get_candidate_files(target_dir, args.recursive)
    old_files = [f for f in all_files if is_older_than(f, cutoff_date)]

    if not old_files:
        logging.info("No files matched the criteria.")
        return

    count = delete_files(old_files, args.dry_run)
    if args.dry_run:
        logging.info(f"[DRY-RUN] {len(old_files)} file(s) would be removed.")
    else:
        logging.info(f"Removed {count} file(s).")


if __name__ == "__main__":
    main()
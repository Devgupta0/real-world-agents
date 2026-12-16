#!/usr/bin/env python3
"""
Task Automator

A small command‑line utility that moves files older than a given number of days
from a source directory to an archive directory.  This helps keep download or
workspace folders tidy without manual effort.

Usage:
  python task_automator.py /path/to/source /path/to/archive [options]

Options:
  -d, --days N       Age threshold in days (default: 30)
  --dry-run          Show what would be moved without performing any changes
  -v, --verbose      Print detailed actions
  -h, --help         Show this help message and exit
"""

import argparse
import os
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Move files older than N days from source to archive.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Directory containing files to evaluate",
    )
    parser.add_argument(
        "archive",
        type=Path,
        help="Directory to receive old files (will be created if missing)",
    )
    parser.add_argument(
        "-d",
        "--days",
        type=int,
        default=30,
        help="Consider files older than this many days as candidates",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without moving any files",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    return parser.parse_args()


def log(message: str, *, verbose: bool = False) -> None:
    """Print a message to stdout if verbose is True."""
    if verbose:
        print(message)


def error(message: str) -> None:
    """Print an error message to stderr."""
    print(f"Error: {message}", file=sys.stderr)


def is_older_than(file_path: Path, cutoff: datetime) -> bool:
    """Return True if the file's modification time is older than cutoff."""
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
    except OSError as exc:
        error(f"Unable to read timestamp for '{file_path}': {exc}")
        return False
    return mtime < cutoff


def ensure_directory(path: Path, *, dry_run: bool, verbose: bool) -> bool:
    """Make sure a directory exists; create it if needed (unless dry‑run)."""
    if path.is_dir():
        return True
    try:
        if dry_run:
            log(f"[DRY‑RUN] Would create directory: {path}", verbose=verbose)
        else:
            path.mkdir(parents=True, exist_ok=True)
            log(f"Created directory: {path}", verbose=verbose)
        return True
    except OSError as exc:
        error(f"Failed to create directory '{path}': {exc}")
        return False


def move_file(src: Path, dst_dir: Path, *, dry_run: bool, verbose: bool) -> None:
    """Move src into dst_dir (or simulate if dry‑run)."""
    dst = dst_dir / src.name
    if dry_run:
        print(f"[DRY‑RUN] Would move: {src} -> {dst}")
        return
    try:
        shutil.move(str(src), str(dst))
        log(f"Moved: {src} -> {dst}", verbose=verbose)
    except OSError as exc:
        error(f"Failed to move '{src}' to '{dst}': {exc}")


def main() -> int:
    args = parse_args()

    # Validate source directory
    if not args.source.is_dir():
        error(f"Source directory does not exist or is not a directory: {args.source}")
        return 1

    # Ensure archive directory exists (or would exist in dry‑run)
    if not ensure_directory(args.archive, dry_run=args.dry_run, verbose=args.verbose):
        return 1

    cutoff = datetime.now() - timedelta(days=args.days)
    log(f"Cutoff datetime: {cutoff.isoformat()}", verbose=args.verbose)

    processed = 0
    moved = 0

    for entry in args.source.iterdir():
        if entry.is_file():
            processed += 1
            if is_older_than(entry, cutoff):
                move_file(entry, args.archive, dry_run=args.dry_run, verbose=args.verbose)
                moved += 1
            else:
                log(f"Skipping recent file: {entry}", verbose=args.verbose)

    print(
        f"Processed {processed} file(s); {'would move' if args.dry_run else 'moved'} {moved} file(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
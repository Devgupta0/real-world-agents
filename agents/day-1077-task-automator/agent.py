#!/usr/bin/env python3
"""
Task Automator: Archive old files

A small utility that moves files older than a given number of days from a source
directory into an archive directory.  It is useful for cleaning up download folders,
log directories, etc.

Usage:
    python task_automator.py --source /path/to/dir --archive /path/to/archive --days 30
    python task_automator.py -s . -a ./old -d 7 --dry-run

Options:
    -s, --source   Path to the directory containing files to evaluate.
    -a, --archive  Destination directory where old files will be moved.
    -d, --days     Age threshold in days; files older than this will be archived.
    --dry-run      Show what would be done without moving any files.
    -h, --help     Show this help message and exit.
"""

import argparse
import sys
import shutil
from pathlib import Path
from datetime import datetime, timedelta


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Archive files older than a given number of days.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-s",
        "--source",
        required=True,
        type=Path,
        help="Directory containing files to evaluate.",
    )
    parser.add_argument(
        "-a",
        "--archive",
        required=True,
        type=Path,
        help="Directory where old files will be moved.",
    )
    parser.add_argument(
        "-d",
        "--days",
        type=int,
        default=30,
        help="Age threshold in days; files older than this are archived.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without moving any files.",
    )
    return parser.parse_args()


def validate_paths(source: Path, archive: Path) -> None:
    if not source.exists():
        sys.exit(f"Error: Source directory does not exist: {source}")
    if not source.is_dir():
        sys.exit(f"Error: Source path is not a directory: {source}")

    if archive.exists() and not archive.is_dir():
        sys.exit(f"Error: Archive path exists but is not a directory: {archive}")
    if not archive.exists():
        try:
            archive.mkdir(parents=True, exist_ok=True)
            print(f"Created archive directory: {archive}")
        except Exception as exc:
            sys.exit(f"Error: Could not create archive directory {archive}: {exc}")


def should_archive(file_path: Path, cutoff: datetime) -> bool:
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        return mtime < cutoff
    except Exception as exc:
        print(f"Warning: Could not read modification time for {file_path}: {exc}")
        return False


def archive_files(source: Path, archive: Path, days: int, dry_run: bool) -> None:
    cutoff = datetime.now() - timedelta(days=days)
    moved = 0
    for item in source.iterdir():
        if item.is_file() and should_archive(item, cutoff):
            dest = archive / item.name
            if dry_run:
                print(f"[DRY RUN] Would move: {item} -> {dest}")
            else:
                try:
                    shutil.move(str(item), str(dest))
                    print(f"Moved: {item} -> {dest}")
                    moved += 1
                except Exception as exc:
                    print(f"Error moving {item} to {dest}: {exc}")

    if dry_run:
        print("[DRY RUN] No files were actually moved.")
    else:
        print(f"Done. {moved} file(s) moved to {archive}.")


def main() -> None:
    args = parse_args()
    validate_paths(args.source, args.archive)
    if args.days < 0:
        sys.exit("Error: --days must be a non‑negative integer.")
    archive_files(args.source, args.archive, args.days, args.dry_run)


if __name__ == "__main__":
    main()
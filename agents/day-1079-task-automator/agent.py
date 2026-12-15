#!/usr/bin/env python3
"""
Task Automator – Archive old files

A small command‑line tool that moves (or copies, in dry‑run mode) files
older than a given age from a source directory to an archive directory.
This helps keep working folders tidy without manual effort.

Usage:
  python task_automator.py -s /path/to/source -d /path/to/archive -a 30
  python task_automator.py -s src -d dst --dry-run

Options:
  -s, --source       Source directory containing the files.
  -d, --dest         Destination (archive) directory.
  -a, --age          Minimum age of files to move, in days (default: 30).
  --dry-run          Show what would be done without moving files.
  -h, --help         Show this help message and exit.
"""

import argparse
import os
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Archive files older than a given number of days."
    )
    parser.add_argument(
        "-s", "--source", required=True, help="Source directory containing files."
    )
    parser.add_argument(
        "-d", "--dest", required=True, help="Destination (archive) directory."
    )
    parser.add_argument(
        "-a",
        "--age",
        type=int,
        default=30,
        help="Minimum age of files to move, in days (default: 30).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without moving any files.",
    )
    return parser.parse_args()


def validate_directory(path: Path, must_exist: bool = True) -> Path:
    if must_exist and not path.is_dir():
        raise FileNotFoundError(f"Directory does not exist: {path}")
    return path.resolve()


def get_eligible_files(source: Path, cutoff: datetime) -> list[Path]:
    eligible = []
    for entry in source.iterdir():
        if entry.is_file():
            try:
                mtime = datetime.fromtimestamp(entry.stat().st_mtime)
                if mtime < cutoff:
                    eligible.append(entry)
            except OSError as e:
                print(f"Warning: cannot access {entry}: {e}", file=sys.stderr)
    return eligible


def archive_files(files: list[Path], dest: Path, dry_run: bool) -> None:
    for file_path in files:
        target = dest / file_path.name
        if dry_run:
            print(f"[DRY RUN] Would move: {file_path} -> {target}")
            continue
        try:
            shutil.move(str(file_path), str(target))
            print(f"Moved: {file_path} -> {target}")
        except Exception as e:
            print(f"Error moving {file_path}: {e}", file=sys.stderr)


def main() -> None:
    args = parse_args()

    try:
        source_dir = validate_directory(Path(args.source))
        dest_dir = validate_directory(Path(args.dest), must_exist=False)
        dest_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    cutoff_date = datetime.now() - timedelta(days=args.age)
    try:
        files_to_archive = get_eligible_files(source_dir, cutoff_date)
    except Exception as e:
        print(f"Error scanning source directory: {e}", file=sys.stderr)
        sys.exit(1)

    if not files_to_archive:
        print("No files meet the criteria; nothing to do.")
        return

    archive_files(files_to_archive, dest_dir, args.dry_run)


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Task Automator: Organize files in a directory by their extensions.

Usage:
  python task_automator.py [-h] [--dry-run] [--target TARGET] source_dir

Positional arguments:
  source_dir           Directory containing files to organize.

Optional arguments:
  -h, --help           Show this help message and exit.
  --dry-run            Show what would be done without moving any files.
  --target TARGET      Destination root directory (default: same as source_dir).

The script scans *source_dir* (non‑recursively) and moves each file into a
sub‑folder named after its file extension (e.g. “txt”, “jpg”). Files without
an extension are placed in a folder named “no_extension”. Errors are reported
but do not stop the whole process.

No secrets are required; all configuration is passed via command‑line
arguments or environment variables.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files in a directory by extension.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "source_dir",
        type=Path,
        help="Directory containing files to organize.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Destination root directory (default: same as source_dir).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without moving files.",
    )
    return parser.parse_args()


def safe_move(src: Path, dst: Path, dry_run: bool) -> None:
    """Move src to dst, creating parent directories as needed."""
    try:
        if dry_run:
            print(f"[DRY RUN] Would move: {src} → {dst}")
            return
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        print(f"Moved: {src} → {dst}")
    except Exception as exc:
        print(f"Error moving {src} → {dst}: {exc}", file=sys.stderr)


def organize_by_extension(source: Path, target_root: Path, dry_run: bool) -> None:
    """Organize files from source into subfolders of target_root based on extension."""
    if not source.is_dir():
        print(f"Error: source_dir '{source}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    for entry in source.iterdir():
        if entry.is_dir():
            # Skip directories (they might be the destination folders themselves)
            continue
        ext = entry.suffix.lower().lstrip(".")
        subfolder = ext if ext else "no_extension"
        destination = target_root / subfolder / entry.name
        safe_move(entry, destination, dry_run)


def main() -> None:
    args = parse_args()
    source_dir = args.source_dir.resolve()
    target_dir = (args.target.resolve() if args.target else source_dir)

    if source_dir == target_dir:
        # When source == target we still need a temporary root for moving inside the same dir.
        target_root = source_dir
    else:
        target_root = target_dir

    print(f"Source directory : {source_dir}")
    print(f"Target directory : {target_root}")
    print(f"Dry run          : {'yes' if args.dry_run else 'no'}\n")

    organize_by_extension(source_dir, target_root, args.dry_run)


if __name__ == "__main__":
    main()
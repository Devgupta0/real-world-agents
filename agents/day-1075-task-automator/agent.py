#!/usr/bin/env python3
"""
Task Automator: Organize files in a directory by their extensions.

Usage:
  python task_automator.py [-s SOURCE] [-t TARGET] [--dry-run] [--verbose]

Options:
  -s, --source   Path to the directory to scan (default: current working directory).
  -t, --target   Path to the directory where organized folders will be created
                 (default: same as source).
  --dry-run      Show what would be done without moving any files.
  --verbose      Print detailed actions and errors.
  -h, --help     Show this help message and exit.

The script creates subfolders named after file extensions (e.g., "pdf", "jpg")
inside the target directory and moves each file there. Empty directories are
left untouched. Errors (e.g., permission issues) are reported but do not stop
the whole process.
"""

import argparse
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Optional


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files by extension.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-s",
        "--source",
        type=Path,
        default=Path.cwd(),
        help="Directory to scan for files.",
    )
    parser.add_argument(
        "-t",
        "--target",
        type=Path,
        default=None,
        help="Directory where sorted folders will be placed. "
             "If omitted, uses the source directory.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without moving files.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output.",
    )
    return parser.parse_args()


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        format="%(levelname)s: %(message)s",
        level=level,
    )


def safe_move(src: Path, dst: Path, dry_run: bool) -> None:
    """Move src to dst, respecting dry-run mode and handling errors."""
    try:
        if dry_run:
            logging.info("[DRY RUN] Would move %s → %s", src, dst)
            return

        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        logging.info("Moved %s → %s", src, dst)
    except Exception as exc:
        logging.error("Failed to move %s → %s: %s", src, dst, exc)


def organize_files(source: Path, target: Path, dry_run: bool) -> None:
    """Iterate over files in source and move them into extension‑named folders."""
    if not source.is_dir():
        logging.error("Source path '%s' is not a directory.", source)
        sys.exit(1)

    if target is None:
        target = source
    else:
        target = target.resolve()
        target.mkdir(parents=True, exist_ok=True)

    for root, _, files in os.walk(source):
        root_path = Path(root)

        # Skip the target directory if it lives inside source to avoid infinite loops
        if target.is_relative_to(root_path):
            continue

        for file_name in files:
            src_file = root_path / file_name
            # Skip if the file is already inside the target structure
            if src_file.is_relative_to(target):
                continue

            ext = src_file.suffix.lower().lstrip(".")
            if not ext:  # files without an extension go to 'no_extension'
                ext = "no_extension"

            dst_dir = target / ext
            dst_file = dst_dir / src_file.name

            # Resolve potential name collisions
            if dst_file.exists():
                counter = 1
                stem = src_file.stem
                while True:
                    new_name = f"{stem}_{counter}{src_file.suffix}"
                    dst_file = dst_dir / new_name
                    if not dst_file.exists():
                        break
                    counter += 1

            safe_move(src_file, dst_file, dry_run)


def main() -> None:
    args = parse_args()
    configure_logging(args.verbose)

    # Resolve paths early to catch errors early
    try:
        source = args.source.resolve(strict=True)
    except FileNotFoundError:
        logging.error("Source directory '%s' does not exist.", args.source)
        sys.exit(1)

    target = args.target.resolve() if args.target else None

    organize_files(source, target, args.dry_run)


if __name__ == "__main__":
    main()
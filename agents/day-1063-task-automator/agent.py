#!/usr/bin/env python3
"""
Task Automator – a tiny CLI utility that tidies up a folder by moving files
into sub‑folders based on their extensions.

Typical usage:
    python task_automator.py /path/to/downloads --dry-run
    python task_automator.py /path/to/downloads --target /path/to/organized

Features
--------
* Works with the standard library only (uses pathlib, shutil, argparse, os, sys).
* `--dry-run` shows the actions without touching the filesystem.
* All configurable values are passed via CLI arguments or environment variables;
  no secrets are hard‑coded.
* Graceful error handling with clear messages for missing directories,
  permission problems, etc.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List

# Optional: read a log level from the environment (no secret involved)
LOG_LEVEL = os.getenv("TASK_AUTOMATOR_LOG_LEVEL", "INFO").upper()


def log(message: str, level: str = "INFO") -> None:
    """Simple logger respecting the TASK_AUTOMATOR_LOG_LEVEL env variable."""
    levels = ("DEBUG", "INFO", "WARNING", "ERROR")
    if level not in levels:
        level = "INFO"
    if levels.index(level) >= levels.index(LOG_LEVEL):
        print(f"[{level}] {message}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organise a directory by moving files into sub‑folders "
                    "named after their extensions."
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Path to the directory containing the files to organise."
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Destination directory. Defaults to the source directory."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making any changes."
    )
    parser.add_argument(
        "--ignore",
        nargs="*",
        default=[],
        metavar="EXT",
        help="File extensions (without dot) to ignore, e.g. --ignore tmp log"
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Walk the source directory recursively."
    )
    return parser.parse_args()


def build_extension_map(files: List[Path], ignore: List[str]) -> Dict[Path, List[Path]]:
    """
    Group files by their lower‑cased suffix (extension) excluding ignored ones.
    Returns a mapping: target_folder_path -> list_of_files_to_move.
    """
    mapping: Dict[Path, List[Path]] = {}
    for file_path in files:
        if not file_path.is_file():
            continue
        ext = file_path.suffix.lower().lstrip(".")
        if ext in ignore:
            log(f"Skipping ignored extension '.{ext}': {file_path}", "DEBUG")
            continue
        # Use 'no_extension' for files without a suffix
        folder_name = ext if ext else "no_extension"
        target_folder = file_path.parent / folder_name
        mapping.setdefault(target_folder, []).append(file_path)
    return mapping


def perform_moves(mapping: Dict[Path, List[Path]], dry_run: bool) -> None:
    """Create target folders and move files accordingly."""
    for target_folder, files in mapping.items():
        if not target_folder.exists():
            if dry_run:
                log(f"[DRY‑RUN] Would create folder: {target_folder}", "INFO")
            else:
                try:
                    target_folder.mkdir(parents=True, exist_ok=True)
                    log(f"Created folder: {target_folder}", "INFO")
                except OSError as exc:
                    log(f"Failed to create folder {target_folder}: {exc}", "ERROR")
                    continue

        for src in files:
            dst = target_folder / src.name
            if dry_run:
                log(f"[DRY‑RUN] Would move: {src} → {dst}", "INFO")
                continue
            try:
                shutil.move(str(src), str(dst))
                log(f"Moved: {src} → {dst}", "INFO")
            except OSError as exc:
                log(f"Failed to move {src} to {dst}: {exc}", "ERROR")


def main() -> int:
    args = parse_args()

    source_dir = args.source.resolve()
    if not source_dir.is_dir():
        log(f"Source directory does not exist or is not a directory: {source_dir}", "ERROR")
        return 1

    target_dir = (args.target.resolve() if args.target else source_dir)
    if not target_dir.is_dir():
        log(f"Target directory does not exist or is not a directory: {target_dir}", "ERROR")
        return 1

    # Gather files
    try:
        if args.recursive:
            files = [p for p in source_dir.rglob("*") if p.is_file()]
        else:
            files = [p for p in source_dir.iterdir() if p.is_file()]
    except OSError as exc:
        log(f"Error while scanning source directory: {exc}", "ERROR")
        return 1

    if not files:
        log("No files found to organise.", "INFO")
        return 0

    ignore_exts = [e.lower().lstrip(".") for e in args.ignore]
    mapping = build_extension_map(files, ignore_exts)

    if not mapping:
        log("All files were ignored; nothing to do.", "INFO")
        return 0

    perform_moves(mapping, args.dry_run)

    return 0


if __name__ == "__main__":
    sys.exit(main())
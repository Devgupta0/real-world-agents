#!/usr/bin/env python3
"""
Task Automator – a tiny CLI tool that organizes files.

Typical everyday pain:
    You download lots of files (PDFs, images, archives…) into a single folder.
    Manually sorting them into sub‑folders based on their extensions wastes time.

What this script does:
    * Scans a source directory (default: current working directory).
    * Moves each file into a sub‑folder of the destination directory that matches
      its file extension (e.g. “.pdf” → “pdf/”).
    * Creates the sub‑folders on‑the‑fly if they do not exist.
    * Supports a “dry‑run” mode where actions are only printed, not executed.
    * All configurable via command‑line arguments; no secrets are hard‑coded.

Usage example:
    $ python task_automator.py -s ~/Downloads -d ~/Sorted --dry-run
    $ python task_automator.py -s ~/Downloads -d ~/Sorted

Run with -h / --help for a full description of arguments.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organise files by moving them into extension‑based subfolders.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "-s",
        "--source",
        type=Path,
        default=Path.cwd(),
        help="Directory containing the files to organise.",
    )
    parser.add_argument(
        "-d",
        "--dest",
        type=Path,
        default=Path.cwd(),
        help="Target directory where organised subfolders will be created.",
    )
    parser.add_argument(
        "-e",
        "--extensions",
        nargs="*",
        metavar="EXT",
        help=(
            "Only process files with these extensions (case‑insensitive, without dot). "
            "If omitted, all files are considered."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving any files.",
    )
    parser.add_argument(
        "--skip-hidden",
        action="store_true",
        default=False,
        help="Ignore hidden files (those starting with a dot).",
    )
    return parser.parse_args()


def collect_files(
    source: Path, extensions: List[str] | None, skip_hidden: bool
) -> List[Path]:
    if not source.is_dir():
        raise NotADirectoryError(f"Source path '{source}' is not a directory.")
    files = []
    for entry in source.iterdir():
        if entry.is_file():
            if skip_hidden and entry.name.startswith("."):
                continue
            if extensions:
                if entry.suffix.lower().lstrip(".") in extensions:
                    files.append(entry)
            else:
                files.append(entry)
    return files


def organise_files(
    files: List[Path], dest: Path, dry_run: bool
) -> None:
    for file_path in files:
        ext = file_path.suffix.lower().lstrip(".") or "no_extension"
        target_dir = dest / ext
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / file_path.name

        if target_path.exists():
            print(
                f"[SKIP] Target already exists: {target_path}",
                file=sys.stderr,
            )
            continue

        if dry_run:
            print(f"[DRY‑RUN] Would move: {file_path} → {target_path}")
        else:
            try:
                shutil.move(str(file_path), str(target_path))
                print(f"[MOVED] {file_path} → {target_path}")
            except Exception as exc:
                print(
                    f"[ERROR] Failed to move {file_path} → {target_path}: {exc}",
                    file=sys.stderr,
                )


def main() -> int:
    args = parse_args()

    # Normalise extensions to lower case without leading dot
    extensions = (
        [ext.lower().lstrip(".") for ext in args.extensions] if args.extensions else None
    )

    try:
        files = collect_files(args.source, extensions, args.skip_hidden)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not files:
        print("[INFO] No files matched the criteria.")
        return 0

    try:
        organise_files(files, args.dest, args.dry_run)
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user.", file=sys.stderr)
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(main())
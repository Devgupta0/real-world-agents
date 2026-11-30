#!/usr/bin/env python3
"""
Task Automator – simple file‑organizer

A tiny utility that scans a source directory and moves (or copies) files into
sub‑folders of a destination directory based on their file extensions.

Features
--------
* Pure standard‑library (only `shutil`, `os`, `pathlib`, `argparse`, `sys`).
* `--dry-run` prints the actions without touching the filesystem.
* Clear `--help` output.
* Graceful error handling with helpful messages.
* No hard‑coded secrets; all configuration comes from CLI arguments or environment.

Example
-------
    python task_automator.py --src ./downloads --dst ./sorted --dry-run
    python task_automator.py --src ./downloads --dst ./sorted --move
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organize files by extension.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--src",
        required=True,
        type=Path,
        help="Source directory containing files to organize.",
    )
    parser.add_argument(
        "--dst",
        required=True,
        type=Path,
        help="Destination directory where sub‑folders will be created.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--move",
        action="store_true",
        help="Move files (default).",
    )
    group.add_argument(
        "--copy",
        action="store_true",
        help="Copy files instead of moving them.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making changes.",
    )
    parser.add_argument(
        "--exts",
        default="",
        type=str,
        help=(
            "Comma‑separated list of extensions to include (e.g. '.txt,.jpg'). "
            "If empty, all files are processed."
        ),
    )
    return parser.parse_args()


def validate_dirs(src: Path, dst: Path) -> None:
    if not src.is_dir():
        sys.exit(f"Error: Source directory does not exist or is not a directory: {src}")
    try:
        dst.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        sys.exit(f"Error: Could not create/access destination directory '{dst}': {exc}")


def get_allowed_exts(exts_arg: str) -> set[str]:
    if not exts_arg.strip():
        return set()
    # Normalise extensions: ensure they start with a dot and are lower‑cased
    exts = {e if e.startswith(".") else f".{e}" for e in exts_arg.split(",")}
    return {e.lower() for e in exts}


def organize(src: Path, dst: Path, *, move: bool, dry_run: bool, allowed_exts: set[str]) -> None:
    action = "Moving" if move else "Copying"
    for entry in src.iterdir():
        if entry.is_dir():
            continue  # skip sub‑directories
        ext = entry.suffix.lower()
        if allowed_exts and ext not in allowed_exts:
            continue  # skip extensions not requested
        target_folder = dst / (ext[1:] if ext else "no_ext")
        target_folder.mkdir(parents=True, exist_ok=True)
        target_path = target_folder / entry.name

        if dry_run:
            print(f"[DRY‑RUN] {action} '{entry}' → '{target_path}'")
            continue

        try:
            if move:
                shutil.move(str(entry), str(target_path))
            else:
                shutil.copy2(str(entry), str(target_path))
            print(f"{action} '{entry}' → '{target_path}'")
        except Exception as exc:
            print(f"Error {action.lower()} '{entry}': {exc}", file=sys.stderr)


def main() -> None:
    args = parse_args()
    src = args.src.resolve()
    dst = args.dst.resolve()
    move = args.move or not args.copy  # default is move
    dry_run = args.dry_run
    allowed_exts = get_allowed_exts(args.exts)

    validate_dirs(src, dst)
    organize(
        src,
        dst,
        move=move,
        dry_run=dry_run,
        allowed_exts=allowed_exts,
    )


if __name__ == "__main__":
    main()
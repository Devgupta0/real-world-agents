#!/usr/bin/env python3
"""
Monthly Bill PDF Organizer

A tiny CLI tool that scans a folder (default: ~/Downloads) for PDF statements,
extracts the year and month from each filename, and moves the files into a
structured directory tree (default: ~/Documents/Bills/<year>/<MM>/).

Features:
  * Works with common filename patterns (e.g. "2023-01-Utility.pdf",
    "January_2023_CreditCard.pdf", "202301_Statement.pdf").
  * Dry‑run mode to preview actions without moving files.
  * Uses only the Python standard library.
  * Graceful error handling and helpful messages.

Example usage:
  $ python3 bill_organizer.py
  $ python3 bill_organizer.py --source /tmp --dest ~/Bills --dry-run
  $ python3 bill_organizer.py --help
"""

import argparse
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

# Mapping of month names (case‑insensitive) to two‑digit numbers.
_MONTH_MAP = {
    name: f"{i:02d}"
    for i, name in enumerate(
        [
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
            "november",
            "december",
        ],
        start=1,
    )
}


def _parse_date_from_name(name: str) -> Optional[Tuple[str, str]]:
    """
    Attempt to extract (year, month) from a filename.

    Supported patterns (case‑insensitive):
      1. YYYY[-_]MM  (e.g. 2023-01, 202301)
      2. YYYY[-_]MonthName (e.g. 2023_January)
      3. MonthName[-_]YYYY (e.g. January_2023)
      4. YYYYMMDD (e.g. 20230115) – month taken from middle two digits.
    Returns a tuple (year, month) where month is two‑digit string,
    or None if no pattern matches.
    """
    name = name.lower()

    # 1. YYYY-MM or YYYY_MM or YYYYMM
    m = re.search(r"(?P<year>\d{4})[-_]?((?P<month>\d{2})|(?P<month_name>[a-z]+))", name)
    if m:
        year = m.group("year")
        month = m.group("month")
        month_name = m.group("month_name")
        if month:
            return year, month
        if month_name and month_name in _MONTH_MAP:
            return year, _MONTH_MAP[month_name]

    # 2. MonthName[-_]YYYY
    m = re.search(r"(?P<month_name>[a-z]+)[-_]?(?P<year>\d{4})", name)
    if m:
        year = m.group("year")
        month_name = m.group("month_name")
        if month_name in _MONTH_MAP:
            return year, _MONTH_MAP[month_name]

    # 3. YYYYMMDD (take month from positions 5‑6)
    m = re.search(r"(?P<year>\d{4})(?P<month>\d{2})\d{2}", name)
    if m:
        return m.group("year"), m.group("month")

    return None


def _move_file(src: Path, dest_dir: Path, dry_run: bool) -> None:
    """
    Move src file into dest_dir (creating the directory if needed).
    If dry_run is True, only print what would be done.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dry_run:
        print(f"[DRY‑RUN] Would move: {src} → {dest}")
    else:
        try:
            shutil.move(str(src), str(dest))
            print(f"Moved: {src} → {dest}")
        except Exception as e:
            print(f"Error moving {src} → {dest}: {e}", file=sys.stderr)


def organize_pdfs(source: Path, destination: Path, dry_run: bool) -> None:
    """
    Scan source for PDFs, determine their dates, and move them under destination.
    """
    if not source.is_dir():
        print(f"Source directory does not exist: {source}", file=sys.stderr)
        sys.exit(1)

    pdf_files = list(source.glob("*.pdf")) + list(source.glob("*.PDF"))
    if not pdf_files:
        print(f"No PDF files found in {source}")
        return

    for pdf_path in pdf_files:
        date = _parse_date_from_name(pdf_path.stem)
        if not date:
            print(f"Skipping (date not found): {pdf_path.name}")
            continue
        year, month = date
        target_dir = destination / year / month
        _move_file(pdf_path, target_dir, dry_run)


def _expand_path(p: str) -> Path:
    """Expand user tilde and resolve to an absolute Path."""
    return Path(os.path.expanduser(p)).resolve()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Organize PDF bills by year/month based on filename patterns."
    )
    parser.add_argument(
        "--source",
        type=str,
        default="~/Downloads",
        help="Folder to scan for PDF statements (default: ~/Downloads).",
    )
    parser.add_argument(
        "--dest",
        type=str,
        default="~/Documents/Bills",
        help="Base folder where organized PDFs will be placed (default: ~/Documents/Bills).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving any files.",
    )
    args = parser.parse_args()

    source_path = _expand_path(args.source)
    dest_path = _expand_path(args.dest)

    organize_pdfs(source_path, dest_path, args.dry_run)


if __name__ == "__main__":
    main()
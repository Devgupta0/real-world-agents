#!/usr/bin/env python3
"""
Monthly Bills PDF Archiver

A small CLI tool that scans a source directory (default: ~/Downloads) for PDF files
whose names contain a month and a year, then moves them into an archive folder
structure like:

    ~/Documents/Bills/<YEAR>/<MONTH_NUMBER>/

The script is safe to run repeatedly and supports a ``--dry-run`` flag to preview
actions without modifying the filesystem.

Usage examples
--------------

Archive all matching PDFs (default locations):
    $ python3 monthly_bills_archiver.py

Specify custom source and destination directories:
    $ python3 monthly_bills_archiver.py --source /path/to/dir --dest /path/to/archive

Preview what would happen without moving files:
    $ python3 monthly_bills_archiver.py --dry-run

Help:
    $ python3 monthly_bills_archiver.py --help
"""

import argparse
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional


# --------------------------------------------------------------------------- #
# Helper functions
# --------------------------------------------------------------------------- #

MONTH_MAP = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12",
}


def parse_month_year(filename: str) -> Optional[Tuple[str, str]]:
    """
    Extract (year, month_number) from a filename.

    Acceptable patterns (case‑insensitive):
        - <MonthName>_<Year>   e.g. "March_2023.pdf"
        - <MonthAbbr> <Year>   e.g. "Mar 23.pdf"
        - <YYYY>-<MM>          e.g. "2023-03.pdf"
        - <MM>_<YYYY>          e.g. "03_2023.pdf"
        - ...any mix where month and year appear consecutively

    Returns:
        (year, month_number) as strings, e.g. ("2023", "03")
        or None if no date can be inferred.
    """
    # Normalise to lower case and replace common separators with spaces
    name = Path(filename).stem.lower()
    name = re.sub(r"[._-]+", " ", name)

    # 1) Look for textual month + year
    m = re.search(r"\b(" + "|".join(MONTH_MAP.keys()) + r")\b[^\d]*?(\d{2,4})\b", name)
    if m:
        month_str, year_str = m.group(1), m.group(2)
        month = MONTH_MAP[month_str]
        year = ("20" + year_str) if len(year_str) == 2 else year_str
        return year, month

    # 2) Look for numeric month-year patterns
    #    a) YYYY-MM or YYYY MM
    m = re.search(r"\b(20\d{2})[^\d]?(\d{1,2})\b", name)
    if m:
        year, month = m.group(1), m.group(2).zfill(2)
        return year, month

    #    b) MM-YYYY or MM_YYYY
    m = re.search(r"\b(\d{1,2})[^\d]?(20\d{2})\b", name)
    if m:
        month, year = m.group(1).zfill(2), m.group(2)
        return year, month

    return None


def find_candidate_pdfs(source: Path) -> List[Path]:
    """Return a list of PDF files under *source* (non‑recursive)."""
    if not source.is_dir():
        raise NotADirectoryError(f"Source path '{source}' is not a directory.")
    return [p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]


def build_destination(dest_root: Path, year: str, month: str) -> Path:
    """Create (if needed) and return the destination directory for a given year/month."""
    dest_dir = dest_root / year / month
    dest_dir.mkdir(parents=True, exist_ok=True)
    return dest_dir


def move_file(src: Path, dst_dir: Path, dry_run: bool) -> None:
    """Move *src* into *dst_dir*, respecting the dry‑run flag."""
    dst = dst_dir / src.name
    if dst.exists():
        # If a file with the same name already exists, add a timestamp suffix.
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        dst = dst_dir / f"{src.stem}_{timestamp}{src.suffix}"
    if dry_run:
        print(f"[DRY‑RUN] Would move: {src} → {dst}")
    else:
        shutil.move(str(src), str(dst))
        print(f"Moved: {src} → {dst}")


def archive_pdfs(
    source: Path,
    dest_root: Path,
    dry_run: bool = False,
) -> None:
    """Core routine that processes PDFs from *source* into *dest_root*."""
    try:
        candidates = find_candidate_pdfs(source)
    except Exception as exc:
        sys.stderr.write(f"Error scanning source directory: {exc}\n")
        sys.exit(1)

    if not candidates:
        print("No PDF files found in the source directory.")
        return

    for pdf in candidates:
        parsed = parse_month_year(pdf.name)
        if not parsed:
            print(f"Skipping (no date found): {pdf.name}")
            continue
        year, month = parsed
        try:
            dst_dir = build_destination(dest_root, year, month)
        except Exception as exc:
            sys.stderr.write(f"Failed to create destination for {pdf.name}: {exc}\n")
            continue
        try:
            move_file(pdf, dst_dir, dry_run)
        except Exception as exc:
            sys.stderr.write(f"Failed to move {pdf.name}: {exc}\n")


def str_path(p: Optional[str]) -> Path:
    """Convert a possibly‑None string to a Path, expanding user/home."""
    return Path(os.path.expanduser(p or ""))


# --------------------------------------------------------------------------- #
# CLI handling
# --------------------------------------------------------------------------- #

def build_argparser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Archive monthly utility/credit‑card PDF statements from Downloads.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--source",
        type=str,
        default="~/Downloads",
        help="Directory to scan for PDF files.",
    )
    parser.add_argument(
        "--dest",
        type=str,
        default="~/Documents/Bills",
        help="Root directory where PDFs will be archived.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without moving any files.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    parser = build_argparser()
    args = parser.parse_args(argv)

    source_path = str_path(args.source).resolve()
    dest_path = str_path(args.dest).resolve()

    print(f"Source: {source_path}")
    print(f"Destination root: {dest_path}")
    print(f"Dry‑run: {args.dry_run}")

    archive_pdfs(source_path, dest_path, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
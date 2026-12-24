#!/usr/bin/env python3
"""
Task Automator – a tiny CLI utility to tidy up a folder.

Features
--------
* Scan a source directory for files older than a given number of days.
* Move those files into an archive sub‑folder (created if needed) and
  optionally compress them into a zip file.
* With ``--dry-run`` the script only prints what it *would* do.
* If ``--upload`` is supplied, the created zip archive is POSTed to a
  remote endpoint.  The endpoint URL and API key are read from the
  environment variables ``TA_UPLOAD_URL`` and ``TA_API_KEY``.
* All arguments are validated and errors are reported with clear messages.

Usage
-----
    python task_automator.py [-h] [--dry-run] [--upload] [--age DAYS]
                             [--zip] source_dir archive_dir

Example
-------
    # Archive files older than 30 days from ~/Downloads to ~/Archives
    python task_automator.py ~/Downloads ~/Archives --age 30

    # Same, but only show what would happen
    python task_automator.py ~/Downloads ~/Archives --age 30 --dry-run

    # Archive and zip, then upload the zip
    python task_automator.py ~/Downloads ~/Archives --age 30 --zip --upload
"""

import argparse
import datetime
import os
import sys
import shutil
import zipfile
from pathlib import Path

# Optional import – only needed for the upload feature.
try:
    import requests  # type: ignore
except Exception:  # pragma: no cover
    requests = None  # noqa: N801


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Archive files older than a given age and optionally upload them."
    )
    parser.add_argument(
        "source_dir",
        type=Path,
        help="Directory to scan for old files.",
    )
    parser.add_argument(
        "archive_dir",
        type=Path,
        help="Directory where old files will be moved (or zipped).",
    )
    parser.add_argument(
        "--age",
        type=int,
        default=30,
        help="Minimum age of files (in days) to be considered old. Default: 30.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making any changes.",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Create a zip archive of the moved files.",
    )
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Upload the created zip archive to a remote endpoint. "
             "Requires environment variables TA_UPLOAD_URL and TA_API_KEY.",
    )
    return parser.parse_args()


def _error(msg: str) -> None:
    print(f"Error: {msg}", file=sys.stderr)
    sys.exit(1)


def find_old_files(source: Path, age_days: int) -> list[Path]:
    cutoff = datetime.datetime.now() - datetime.timedelta(days=age_days)
    old_files = []
    for entry in source.iterdir():
        if entry.is_file():
            try:
                mtime = datetime.datetime.fromtimestamp(entry.stat().st_mtime)
                if mtime < cutoff:
                    old_files.append(entry)
            except OSError as exc:
                print(f"Skipping {entry}: {exc}", file=sys.stderr)
    return old_files


def move_files(files: list[Path], dest: Path, dry_run: bool) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for f in files:
        target = dest / f.name
        if dry_run:
            print(f"[DRY] Would move: {f} -> {target}")
        else:
            try:
                shutil.move(str(f), str(target))
                print(f"Moved: {f} -> {target}")
            except Exception as exc:
                print(f"Failed to move {f}: {exc}", file=sys.stderr)


def create_zip(archive_dir: Path, zip_path: Path, dry_run: bool) -> None:
    if dry_run:
        print(f"[DRY] Would create zip archive: {zip_path}")
        return
    try:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file_path in archive_dir.iterdir():
                if file_path.is_file():
                    zf.write(file_path, arcname=file_path.name)
        print(f"Created zip archive: {zip_path}")
    except Exception as exc:
        _error(f"Failed to create zip archive: {exc}")


def upload_zip(zip_path: Path) -> None:
    if requests is None:
        _error("The 'requests' library is required for uploading but is not installed.")
    upload_url = os.getenv("TA_UPLOAD_URL")
    api_key = os.getenv("TA_API_KEY")
    if not upload_url or not api_key:
        _error("Environment variables TA_UPLOAD_URL and TA_API_KEY must be set for uploading.")
    try:
        with zip_path.open("rb") as f:
            files = {"file": (zip_path.name, f, "application/zip")}
            headers = {"Authorization": f"Bearer {api_key}"}
            resp = requests.post(upload_url, files=files, headers=headers, timeout=30)
        if resp.status_code == 200:
            print(f"Upload successful: {resp.text}")
        else:
            _error(f"Upload failed with status {resp.status_code}: {resp.text}")
    except Exception as exc:
        _error(f"Exception during upload: {exc}")


def main() -> None:
    args = parse_args()

    if not args.source_dir.is_dir():
        _error(f"Source directory does not exist: {args.source_dir}")

    old_files = find_old_files(args.source_dir, args.age)
    if not old_files:
        print("No files older than the specified age were found.")
        return

    move_files(old_files, args.archive_dir, args.dry_run)

    zip_path = None
    if args.zip:
        zip_name = f"archive_{datetime.datetime.now():%Y%m%d_%H%M%S}.zip"
        zip_path = args.archive_dir / zip_name
        create_zip(args.archive_dir, zip_path, args.dry_run)

    if args.upload:
        if not zip_path:
            _error("Upload requested but no zip archive was created. Use --zip.")
        upload_zip(zip_path)


if __name__ == "__main__":
    main()
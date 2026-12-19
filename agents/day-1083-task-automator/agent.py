#!/usr/bin/env python3
"""
Task Automator
==============

A tiny utility to tidy up a folder by moving files into sub‑folders based on
their extensions and optionally deleting files older than a given age.

Features
--------
* Organise files:  <source_dir>/example.pdf → <target_dir>/pdf/example.pdf
* Delete old files:  remove files older than N days (optional)
* Dry‑run mode: preview actions without making changes
* Configurable via CLI; no secrets are hard‑coded (reads optional WEBHOOK_URL
  from the environment to send a simple JSON notification)

Usage
-----
    python task_automator.py --source /path/to/downloads [options]

Run ``python task_automator.py -h`` for a full list of arguments.
"""

import argparse
import datetime
import json
import logging
import os
import sys
import shutil
from pathlib import Path

# Optional: send a simple webhook notification if the user provides a URL.
try:
    import requests
except ImportError:  # pragma: no cover
    requests = None


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Organise a folder by file type and optionally prune old files."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to the folder containing files to organise.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        help="Destination folder (defaults to the source folder).",
    )
    parser.add_argument(
        "--days",
        type=int,
        metavar="N",
        help="Delete files older than N days. Disabled if omitted.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without modifying the filesystem.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Increase output verbosity.",
    )
    return parser.parse_args()


def send_notification(message: str) -> None:
    """Send a JSON payload to a webhook URL defined in the environment."""
    webhook_url = os.getenv("WEBHOOK_URL")
    if not webhook_url or not requests:
        return
    payload = {"text": message, "timestamp": datetime.datetime.utcnow().isoformat()}
    try:
        resp = requests.post(webhook_url, json=payload, timeout=5)
        resp.raise_for_status()
        logging.debug("Notification sent successfully.")
    except Exception as exc:  # pragma: no cover
        logging.warning(f"Failed to send notification: {exc}")


def is_older_than(file_path: Path, days: int) -> bool:
    """Return True if file_path's modification time is older than *days*."""
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    mtime = datetime.datetime.fromtimestamp(file_path.stat().st_mtime)
    return mtime < cutoff


def organise_file(file_path: Path, target_root: Path, dry_run: bool) -> None:
    """Move *file_path* into a sub‑folder named after its lower‑cased suffix."""
    if not file_path.is_file():
        return
    ext = file_path.suffix.lower().lstrip(".") or "no_ext"
    dest_dir = target_root / ext
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / file_path.name

    if dest_path.samefile(file_path):
        logging.debug(f"File already in correct location: {file_path}")
        return

    if dry_run:
        logging.info(f"[DRY‑RUN] Would move: {file_path} → {dest_path}")
    else:
        try:
            shutil.move(str(file_path), str(dest_path))
            logging.info(f"Moved: {file_path} → {dest_path}")
        except Exception as exc:
            logging.error(f"Failed to move {file_path}: {exc}")


def delete_old_file(file_path: Path, dry_run: bool) -> None:
    """Delete *file_path* if it is a file."""
    if dry_run:
        logging.info(f"[DRY‑RUN] Would delete: {file_path}")
    else:
        try:
            file_path.unlink()
            logging.info(f"Deleted: {file_path}")
        except Exception as exc:
            logging.error(f"Failed to delete {file_path}: {exc}")


def main() -> int:
    args = parse_args()
    configure_logging(args.verbose)

    source = args.source.resolve()
    target = (args.target or source).resolve()

    if not source.is_dir():
        logging.error(f"Source directory does not exist: {source}")
        return 1

    if not target.is_dir():
        try:
            if args.dry_run:
                logging.info(f"[DRY‑RUN] Would create target directory: {target}")
            else:
                target.mkdir(parents=True)
                logging.info(f"Created target directory: {target}")
        except Exception as exc:
            logging.error(f"Unable to create target directory {target}: {exc}")
            return 1

    # Walk the source directory (non‑recursive for simplicity)
    for entry in source.iterdir():
        try:
            if entry.is_file():
                # Delete old files first (if requested)
                if args.days is not None and is_older_than(entry, args.days):
                    delete_old_file(entry, args.dry_run)
                    continue  # Skip organising deleted files

                organise_file(entry, target, args.dry_run)
        except Exception as exc:  # pragma: no cover
            logging.error(f"Unexpected error handling {entry}: {exc}")

    # Final optional notification
    if not args.dry_run:
        send_notification(
            f"Task Automator completed for {source} (target: {target})."
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
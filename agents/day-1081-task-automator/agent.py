#!/usr/bin/env python3
"""
Task Automator: Clean up old files in a directory.

A common repetitive task is deleting or archiving files that are older than a
certain number of days. This script automates that process.

Usage:
    python task_automator.py --path /path/to/dir --days 30 [--recycle /path/to/trash] [--dry-run]

Options:
    --path PATH          Directory to scan (required).
    --days N             Delete files older than N days (required).
    --recycle DIR        Move old files to DIR instead of deleting them.
    --dry-run            Show what would be done without making changes.
    -h, --help           Show this help message and exit.

Environment:
    No secrets are needed for this script. If you integrate it with a remote
    logging service, set LOGGING_TOKEN in the environment; the script will
    ignore it if not present.
"""
import argparse
import os
import sys
import time
import shutil
import logging
from datetime import datetime, timedelta

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
    stream=sys.stderr,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Delete or recycle files older than a given age."
    )
    parser.add_argument(
        "--path",
        required=True,
        help="Directory to scan for old files.",
    )
    parser.add_argument(
        "--days",
        type=int,
        required=True,
        help="Age threshold in days; files older than this will be processed.",
    )
    parser.add_argument(
        "--recycle",
        help="If set, old files are moved to this directory instead of being deleted.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show actions without modifying the filesystem.",
    )
    return parser.parse_args()


def validate_paths(base_path: str, recycle_path: str | None) -> None:
    if not os.path.isdir(base_path):
        raise NotADirectoryError(f"Specified path does not exist or is not a directory: {base_path}")

    if recycle_path:
        if not os.path.isdir(recycle_path):
            raise NotADirectoryError(f"Recycle path does not exist or is not a directory: {recycle_path}")
        # Ensure recycle dir is not inside the base path (avoid loops)
        abs_base = os.path.abspath(base_path)
        abs_recycle = os.path.abspath(recycle_path)
        if os.path.commonpath([abs_base, abs_recycle]) == abs_base:
            raise ValueError("Recycle directory must not be a subdirectory of the target path.")


def get_cutoff_timestamp(days: int) -> float:
    """Return the Unix timestamp for files older than `days`."""
    cutoff_date = datetime.now() - timedelta(days=days)
    return cutoff_date.timestamp()


def process_file(
    file_path: str,
    recycle_dir: str | None,
    dry_run: bool,
) -> None:
    """Delete or move a file depending on arguments."""
    if recycle_dir:
        dest_path = os.path.join(recycle_dir, os.path.basename(file_path))
        action = f"Move to {dest_path}"
        if not dry_run:
            try:
                shutil.move(file_path, dest_path)
                logging.info("Moved: %s -> %s", file_path, dest_path)
            except Exception as exc:
                logging.error("Failed to move %s: %s", file_path, exc)
        else:
            logging.info("[Dry-run] %s", action)
    else:
        action = "Delete"
        if not dry_run:
            try:
                os.remove(file_path)
                logging.info("Deleted: %s", file_path)
            except Exception as exc:
                logging.error("Failed to delete %s: %s", file_path, exc)
        else:
            logging.info("[Dry-run] %s: %s", action, file_path)


def main() -> int:
    try:
        args = parse_args()
        validate_paths(args.path, args.recycle)

        cutoff_ts = get_cutoff_timestamp(args.days)
        processed = 0

        for root, _, files in os.walk(args.path):
            for name in files:
                file_path = os.path.join(root, name)
                try:
                    mtime = os.path.getmtime(file_path)
                except OSError as exc:
                    logging.warning("Cannot access %s: %s", file_path, exc)
                    continue

                if mtime < cutoff_ts:
                    process_file(file_path, args.recycle, args.dry_run)
                    processed += 1

        logging.info("Processed %d file(s).", processed)
        return 0
    except Exception as exc:
        logging.error("Error: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
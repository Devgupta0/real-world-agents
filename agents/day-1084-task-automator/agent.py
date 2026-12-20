#!/usr/bin/env python3
"""
Task Automator

A tiny command‑line utility that downloads a (JSON/CSV) report from a web
service that requires an API key and stores it locally with a date‑stamped
filename.

Features
--------
* Uses only the Python standard library (falls back to urllib if `requests`
  is not installed).
* API key is read from the environment variable ``TASK_AUTOMATOR_API_KEY``.
* ``--dry-run`` prints the actions without performing any network request
  or file write.
* Graceful error handling with clear messages.
* ``--help`` shows usage information.

Example
-------
$ export TASK_AUTOMATOR_API_KEY=abcd1234
$ python task_automator.py --url https://example.com/report.csv --output-dir ./reports
Downloaded 2.3 MiB to ./reports/report_2023-11-27.csv
"""
import argparse
import os
import sys
import datetime
import pathlib
import json
import traceback

# Try to import requests; if unavailable, we will use urllib
try:
    import requests
    _HAS_REQUESTS = True
except ImportError:  # pragma: no cover
    import urllib.request
    import urllib.error
    _HAS_REQUESTS = False


def _download(url: str, headers: dict) -> bytes:
    """Download data from *url* using either ``requests`` or ``urllib``."""
    if _HAS_REQUESTS:
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            resp.raise_for_status()
            return resp.content
        except requests.RequestException as exc:
            raise RuntimeError(f"Network error (requests): {exc}") from exc
    else:
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"HTTP error {exc.code}: {exc.reason}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Network error (urllib): {exc.reason}") from exc


def _human_size(num_bytes: int) -> str:
    """Return a human‑readable string for *num_bytes*."""
    for unit in ['B', 'KiB', 'MiB', 'GiB', 'TiB']:
        if num_bytes < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} PiB"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Download a report from a URL using an API key and save it locally."
    )
    parser.add_argument(
        "--url",
        required=True,
        help="Full URL of the report to download (e.g. https://example.com/report.csv).",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory where the downloaded file will be stored. Defaults to the current directory.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without performing any network request or file write.",
    )
    parser.add_argument(
        "--filename-prefix",
        default="report",
        help="Prefix for the saved file name. The final name will be "
             "<prefix>_YYYY-MM-DD.<ext> (default: %(default)s).",
    )
    args = parser.parse_args(argv)

    api_key = os.getenv("TASK_AUTOMATOR_API_KEY")
    if not api_key:
        parser.error(
            "Environment variable TASK_AUTOMATOR_API_KEY is not set. "
            "Set it to your service API key before running the script."
        )

    # Determine file extension from URL (fallback to .dat)
    ext = pathlib.Path(args.url).suffix or ".dat"
    today = datetime.date.today().isoformat()
    filename = f"{args.filename_prefix}_{today}{ext}"
    output_path = pathlib.Path(args.output_dir).expanduser().resolve() / filename

    if args.dry_run:
        print("[DRY RUN] Would download:", args.url)
        print("[DRY RUN] Using API key from environment (not shown).")
        print(f"[DRY RUN] Would write to: {output_path}")
        return 0

    # Ensure output directory exists
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"Error creating directory {output_path.parent}: {exc}", file=sys.stderr)
        return 1

    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        data = _download(args.url, headers)
    except Exception as exc:
        print(f"Failed to download: {exc}", file=sys.stderr)
        if os.getenv("TASK_AUTOMATOR_DEBUG"):
            traceback.print_exc()
        return 1

    try:
        with open(output_path, "wb") as fp:
            fp.write(data)
    except OSError as exc:
        print(f"Failed to write file {output_path}: {exc}", file=sys.stderr)
        return 1

    size_human = _human_size(len(data))
    print(f"Downloaded {size_human} to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
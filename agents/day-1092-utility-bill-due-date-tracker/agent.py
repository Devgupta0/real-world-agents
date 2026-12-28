#!/usr/bin/env python3
"""
Utility Bill Due Date Tracker

A tiny CLI tool that scans a folder (or an IMAP inbox) for new PDF bills,
extracts a due date using simple regex heuristics, and logs each bill to a CSV
file.

Features
--------
- Scan a local directory for *.pdf files.
- Optional IMAP support (download unseen PDF attachments).
- Extract dates like "Due Date: 04/15/2024" or "Pay by 2024-04-15".
- Log entries to a CSV file (filename, due_date, added_timestamp).
- Dry‑run mode to preview actions without writing files.
- All configuration via command‑line arguments or environment variables.
- Pure Python standard library (no external dependencies).

Usage
-----
$ python3 bill_tracker.py --folder ./bills --csv ./bills.csv
$ python3 bill_tracker.py --imap --csv ./bills.csv --dry-run

Environment variables (required for IMAP)
-----------------------------------------
- EMAIL_USER : IMAP username (e.g., email address)
- EMAIL_PASS : IMAP password
- IMAP_SERVER: IMAP server host (e.g., imap.gmail.com)
- IMAP_FOLDER: Remote mailbox to search (default: INBOX)
"""

import argparse
import csv
import datetime
import email
import imaplib
import logging
import os
import re
import sys
from pathlib import Path
from typing import Optional, Tuple

# --------------------------------------------------------------------------- #
# Logging configuration
# --------------------------------------------------------------------------- #
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
    stream=sys.stderr,
)


# --------------------------------------------------------------------------- #
# Date extraction utilities
# --------------------------------------------------------------------------- #
_DATE_REGEX = re.compile(
    r"""
    (?:
        (?:Due\s*Date|Due|Pay\s*by|Pay\s*by\s*date)   # optional label
        [\s:]*                                        # optional separator
    )?
    (?P<date>
        \d{1,2}[\/\.\-]\d{1,2}[\/\.\-]\d{2,4}          # 04/15/2024 or 4-15-24
        |
        \d{4}[\/\.\-]\d{1,2}[\/\.\-]\d{1,2}           # 2024-04-15
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Try common date formats for normalization
_DATE_FORMATS = [
    "%m/%d/%Y",
    "%m/%d/%y",
    "%d/%m/%Y",
    "%d/%m/%y",
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y.%m.%d",
    "%d-%b-%Y",
    "%d-%b-%y",
]


def _parse_date(raw: str) -> Optional[str]:
    """Normalize a raw date string to ISO format (YYYY-MM-DD)."""
    for fmt in _DATE_FORMATS:
        try:
            dt = datetime.datetime.strptime(raw, fmt)
            return dt.date().isoformat()
        except ValueError:
            continue
    # Fallback: try parsing with dateutil if installed (not required)
    return None


def extract_due_date(text: str) -> Optional[str]:
    """Return the first due date found in *text* (ISO format) or None."""
    match = _DATE_REGEX.search(text)
    if not match:
        return None
    raw_date = match.group("date")
    norm = _parse_date(raw_date)
    if norm:
        return norm
    # If we couldn't parse, return the raw string (still useful)
    return raw_date


# --------------------------------------------------------------------------- #
# PDF handling (text extraction)
# --------------------------------------------------------------------------- #
def _read_pdf_as_text(path: Path) -> str:
    """
    Very naive PDF text extraction: read the binary, decode as UTF‑8 ignoring
    errors, and return the resulting string. Works for many text‑based PDFs.
    """
    try:
        data = path.read_bytes()
        return data.decode("utf-8", errors="ignore")
    except Exception as exc:
        logging.error("Failed to read PDF %s: %s", path, exc)
        return ""


def process_pdf_file(pdf_path: Path) -> Optional[str]:
    """Extract a due date from *pdf_path*; return ISO date string or None."""
    logging.debug("Processing PDF: %s", pdf_path)
    text = _read_pdf_as_text(pdf_path)
    if not text:
        return None
    return extract_due_date(text)


# --------------------------------------------------------------------------- #
# CSV logging
# --------------------------------------------------------------------------- #
def _ensure_csv(csv_path: Path) -> None:
    """Create CSV with header if it does not exist."""
    if not csv_path.exists():
        logging.info("Creating new CSV log at %s", csv_path)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["filename", "due_date", "added_at"])


def log_bill(csv_path: Path, filename: str, due_date: str, dry_run: bool) -> None:
    """Append a record to the CSV log."""
    added_at = datetime.datetime.utcnow().isoformat()
    if dry_run:
        logging.info("[DRY‑RUN] Would log: %s, %s, %s", filename, due_date, added_at)
        return
    _ensure_csv(csv_path)
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([filename, due_date, added_at])
    logging.info("Logged %s (due %s)", filename, due_date)


# --------------------------------------------------------------------------- #
# IMAP helper
# --------------------------------------------------------------------------- #
def imap_download_pdfs(
    server: str,
    user: str,
    password: str,
    remote_folder: str,
    dest_folder: Path,
    dry_run: bool,
) -> None:
    """Connect to IMAP, fetch unseen PDF attachments, save to *dest_folder*."""
    logging.info("Connecting to IMAP server %s", server)
    try:
        imap = imaplib.IMAP4_SSL(server)
        imap.login(user, password)
    except imaplib.IMAP4.error as exc:
        logging.error("IMAP login failed: %s", exc)
        return

    try:
        typ, data = imap.select(remote_folder)
        if typ != "OK":
            logging.error("Failed to select folder %s: %s", remote_folder, data)
            return

        typ, msg_nums = imap.search(None, "UNSEEN")
        if typ != "OK":
            logging.error("Search failed: %s", msg_nums)
            return

        ids = msg_nums[0].split()
        logging.info("Found %d unseen messages", len(ids))

        for num in ids:
            typ, msg_data = imap.fetch(num, "(RFC822)")
            if typ != "OK":
                logging.warning("Failed to fetch message %s", num)
                continue

            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            for part in msg.walk():
                if part.get_content_maintype() != "application":
                    continue
                filename = part.get_filename()
                if not filename or not filename.lower().endswith(".pdf"):
                    continue

                payload = part.get_payload(decode=True)
                if not payload:
                    continue

                dest_path = dest_folder / filename
                if dry_run:
                    logging.info("[DRY‑RUN] Would download %s to %s", filename, dest_path)
                else:
                    dest_folder.mkdir(parents=True, exist_ok=True)
                    with dest_path.open("wb") as f:
                        f.write(payload)
                    logging.info("Saved attachment %s", dest_path)

            # Mark as seen
            imap.store(num, "+FLAGS", "\\Seen")
    finally:
        imap.logout()


# --------------------------------------------------------------------------- #
# Main CLI
# --------------------------------------------------------------------------- #
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Track utility bill due dates from PDFs."
    )
    parser.add_argument(
        "--folder",
        type=Path,
        default=Path("./bills"),
        help="Local directory to scan for PDF bills (default: ./bills)",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("./bills.csv"),
        help="CSV file to store the log (default: ./bills.csv)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without writing files or downloading.",
    )
    parser.add_argument(
        "--imap",
        action="store_true",
        help="Fetch unseen PDF attachments from an IMAP mailbox before scanning.",
    )
    parser.add_argument(
        "--imap-folder",
        default=os.getenv("IMAP_FOLDER", "INBOX"),
        help="Remote IMAP folder to search (default: INBOX or $IMAP_FOLDER)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Step 1: optional IMAP download
    if args.imap:
        imap_user = os.getenv("EMAIL_USER")
        imap_pass = os.getenv("EMAIL_PASS")
        imap_server = os.getenv("IMAP_SERVER")
        if not all([imap_user, imap_pass, imap_server]):
            logging.error(
                "IMAP requested but EMAIL_USER, EMAIL_PASS, or IMAP_SERVER env vars missing."
            )
            sys.exit(1)
        imap_download_pdfs(
            server=imap_server,
            user=imap_user,
            password=imap_pass,
            remote_folder=args.imap_folder,
            dest_folder=args.folder,
            dry_run=args.dry_run,
        )

    # Step 2: scan folder for PDFs
    if not args.folder.is_dir():
        logging.error("Folder %s does not exist or is not a directory.", args.folder)
        sys.exit(1)

    pdf_files = sorted(args.folder.glob("*.pdf"))
    if not pdf_files:
        logging.info("No PDF files found in %s.", args.folder)
        return

    for pdf_path in pdf_files:
        due_date = process_pdf_file(pdf_path)
        if not due_date:
            logging.warning("No due date found in %s", pdf_path.name)
            continue
        log_bill(args.csv, pdf_path.name, due_date, args.dry_run)


if __name__ == "__main__":
    main()
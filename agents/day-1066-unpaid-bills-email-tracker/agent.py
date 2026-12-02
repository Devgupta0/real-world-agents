#!/usr/bin/env python3
"""
unpaid_bills_email_tracker.py

A tiny automation agent that scans an IMAP inbox for bill attachments,
stores them locally and records their due dates in a CSV file.
It helps you keep track of unpaid monthly bills and avoid late fees.

Usage:
  python unpaid_bills_email_tracker.py [options]

Options:
  -h, --help            Show this help message and exit.
  --folder PATH         Directory where attachments will be saved
                        (default: ./bills).
  --csv FILE            CSV file used for tracking (default: bills.csv).
  --dry-run             Do not write files or modify the CSV; just show actions.
  --list-upcoming DAYS  List unpaid bills whose due date is within the next
                        DAYS days (default: 7). If omitted, the script only
                        scans the mailbox.

Environment variables (required):
  IMAP_HOST   IMAP server hostname (e.g. imap.gmail.com)
  IMAP_USER   Username/email address for the mailbox
  IMAP_PASS   Password or app‑specific password for the mailbox
"""

import argparse
import csv
import imaplib
import os
import re
import sys
import email
import logging
from datetime import datetime, timedelta
from email import policy
from email.utils import parsedate_to_datetime
from pathlib import Path

# Configure simple logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
log = logging.getLogger(__name__)

# Regex to pull a date from a filename, e.g. "ElectricBill_2024-09-15.pdf"
FILENAME_DATE_RE = re.compile(r'(\d{4}[/-]\d{2}[/-]\d{2})')
# Fallback regex for common US format in email bodies: "Due Date: 09/15/2024"
BODY_DATE_RE = re.compile(r'Due\s*Date[:\s]*([0-9]{1,2}[/-][0-9]{1,2}[/-][0-9]{2,4})', re.I)


def get_env(var_name: str) -> str:
    """Return the value of an environment variable or exit with a clear error."""
    val = os.getenv(var_name)
    if not val:
        log.error(f"Missing required environment variable: {var_name}")
        sys.exit(1)
    return val


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Track unpaid bill attachments from an IMAP mailbox."
    )
    parser.add_argument(
        "--folder",
        type=Path,
        default=Path("./bills"),
        help="Directory where attachments will be saved (default: ./bills).",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("bills.csv"),
        help="CSV file used for tracking (default: bills.csv).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Do not write files or modify the CSV; just show actions.",
    )
    parser.add_argument(
        "--list-upcoming",
        type=int,
        nargs="?",
        const=7,
        help=(
            "List unpaid bills whose due date is within the next N days "
            "(default: 7). If omitted, the script only scans the mailbox."
        ),
    )
    return parser.parse_args()


def connect_imap(host: str, user: str, password: str) -> imaplib.IMAP4_SSL:
    """Establish an IMAP SSL connection."""
    try:
        imap = imaplib.IMAP4_SSL(host)
        imap.login(user, password)
        log.info("IMAP login successful.")
        return imap
    except imaplib.IMAP4.error as e:
        log.error(f"IMAP login failed: {e}")
        sys.exit(1)


def fetch_unseen_uids(imap: imaplib.IMAP4_SSL) -> list:
    """Return a list of UIDs for all messages in INBOX (including seen)."""
    imap.select("INBOX")
    typ, data = imap.uid('search', None, 'ALL')
    if typ != 'OK':
        log.error("Failed to search mailbox.")
        sys.exit(1)
    uids = data[0].split()
    log.info(f"Found {len(uids)} messages in INBOX.")
    return uids


def extract_due_date_from_filename(filename: str) -> datetime | None:
    """Try to find a date in the filename."""
    m = FILENAME_DATE_RE.search(filename)
    if m:
        try:
            return datetime.strptime(m.group(1), "%Y-%m-%d")
        except ValueError:
            try:
                return datetime.strptime(m.group(1), "%Y/%m/%d")
            except ValueError:
                return None
    return None


def extract_due_date_from_body(body: str) -> datetime | None:
    """Search email body for a due date pattern."""
    m = BODY_DATE_RE.search(body)
    if m:
        for fmt in ("%m/%d/%Y", "%m-%d-%Y", "%m/%d/%y", "%m-%d-%y"):
            try:
                return datetime.strptime(m.group(1), fmt)
            except ValueError:
                continue
    return None


def process_message(imap: imaplib.IMAP4_SSL, uid: bytes, args: argparse.Namespace, existing_uids: set):
    """Download attachments, infer due dates, and record in CSV."""
    typ, msg_data = imap.uid('fetch', uid, '(RFC822)')
    if typ != 'OK':
        log.warning(f"Failed to fetch message UID {uid.decode()}. Skipping.")
        return None

    raw_email = msg_data[0][1]
    message = email.message_from_bytes(raw_email, policy=policy.default)

    # Skip if already processed
    if uid.decode() in existing_uids:
        log.debug(f"UID {uid.decode()} already recorded. Skipping.")
        return None

    received_dt = parsedate_to_datetime(message['Date'])
    attachments = []

    for part in message.iter_attachments():
        filename = part.get_filename()
        if not filename:
            continue
        # Simple filter: consider typical document types
        if not filename.lower().endswith(('.pdf', '.png', '.jpg', '.jpeg')):
            continue

        due_date = extract_due_date_from_filename(filename)

        # If not found in filename, try body
        if due_date is None:
            if message.is_multipart():
                # Concatenate text parts for searching
                body_parts = [
                    p.get_content()
                    for p in message.walk()
                    if p.get_content_type() == 'text/plain'
                ]
                body = "\n".join(body_parts)
            else:
                body = message.get_body(preferencelist=('plain',)).get_content()
            due_date = extract_due_date_from_body(body)

        # Default: no due date known
        due_str = due_date.strftime("%Y-%m-%d") if due_date else ""

        # Save attachment
        target_path = args.folder / filename
        if args.dry_run:
            log.info(f"[DRY RUN] Would save attachment to {target_path}")
        else:
            args.folder.mkdir(parents=True, exist_ok=True)
            with open(target_path, "wb") as f:
                f.write(part.get_content())
            log.info(f"Saved attachment to {target_path}")

        attachments.append({
            "uid": uid.decode(),
            "filename": filename,
            "filepath": str(target_path),
            "received": received_dt.isoformat(),
            "due": due_str,
            "paid": "False",
        })

    return attachments


def load_existing_records(csv_path: Path) -> tuple[list[dict], set]:
    """Load CSV records and return list and set of UIDs already stored."""
    records = []
    uids = set()
    if csv_path.is_file():
        with csv_path.open(newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)
                uids.add(row["uid"])
    return records, uids


def append_records(csv_path: Path, new_records: list[dict], dry_run: bool):
    """Append new rows to the CSV file."""
    if not new_records:
        return
    fieldnames = ["uid", "filename", "filepath", "received", "due", "paid"]
    if dry_run:
        log.info(f"[DRY RUN] Would append {len(new_records)} record(s) to {csv_path}")
        return
    write_header = not csv_path.is_file()
    with csv_path.open('a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerows(new_records)
    log.info(f"Appended {len(new_records)} new record(s) to {csv_path}")


def list_upcoming(csv_path: Path, days: int):
    """Print unpaid bills with due dates within the next `days` days."""
    if not csv_path.is_file():
        log.info("No tracking CSV found; nothing to list.")
        return
    upcoming = []
    now = datetime.now()
    limit = now + timedelta(days=days)
    with csv_path.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("paid", "False").lower() == "true":
                continue
            due_str = row.get("due", "")
            if not due_str:
                continue
            try:
                due_dt = datetime.strptime(due_str, "%Y-%m-%d")
            except ValueError:
                continue
            if now <= due_dt <= limit:
                upcoming.append((due_dt, row))

    if not upcoming:
        log.info(f"No unpaid bills due in the next {days} day(s).")
        return

    upcoming.sort()
    print(f"Unpaid bills due within the next {days} day(s):")
    for due_dt, row in upcoming:
        print(f" - {row['filename']} (due {due_dt.date()}, received {row['received'][:10]})")


def main():
    args = parse_args()

    # Load existing CSV data
    existing_records, existing_uids = load_existing_records(args.csv)

    # If list-upcoming requested, do it and exit (no mailbox scan)
    if args.list_upcoming is not None:
        list_upcoming(args.csv, args.list_upcoming)
        return

    # Verify environment variables
    imap_host = get_env("IMAP_HOST")
    imap_user = get_env("IMAP_USER")
    imap_pass = get_env("IMAP_PASS")

    # Connect to IMAP
    imap = connect_imap(imap_host, imap_user, imap_pass)

    try:
        uids = fetch_unseen_uids(imap)
        all_new_records = []
        for uid in uids:
            new_attachments = process_message(imap, uid, args, existing_uids)
            if new_attachments:
                all_new_records.extend(new_attachments)
        append_records(args.csv, all_new_records, args.dry_run)
    finally:
        imap.logout()
        log.info("Logged out from IMAP server.")


if __name__ == "__main__":
    main()
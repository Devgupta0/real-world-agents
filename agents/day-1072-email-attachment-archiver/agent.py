#!/usr/bin/env python3
"""
Email Attachment Archiver

A tiny CLI tool that connects to an IMAP mailbox, scans unread messages in a
specified folder and downloads every attachment to a local directory.

Usage:
  python email_archiver.py [options]

Options:
  --host HOST          IMAP server hostname (or set EMAIL_HOST env var)
  --user USER          IMAP username (or set EMAIL_USER env var)
  --folder FOLDER      Mailbox folder to scan (default: INBOX)
  --output-dir DIR     Directory where attachments will be saved
                       (default: ./attachments)
  --dry-run            Do everything except writing files or marking messages
  -h, --help           Show this help message and exit
"""
import argparse
import imaplib
import logging
import os
import sys
import email
import pathlib
import datetime
import time
from email.header import decode_header, make_header

# ----------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------
def getenv(key, default=None):
    """Return environment variable value or default (None means required)."""
    val = os.getenv(key, default)
    if val is None:
        raise RuntimeError(f"Missing required environment variable: {key}")
    return val

def decode_str(s):
    """Decode RFC2047 encoded header strings."""
    try:
        return str(make_header(decode_header(s)))
    except Exception:
        return s

def safe_filename(name):
    """Sanitize a filename and avoid collisions."""
    name = "".join(c for c in name if c.isalnum() or c in "._- ").strip()
    if not name:
        name = "attachment"
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{timestamp}_{name}"

def connect_imap(host, user, password):
    try:
        imap = imaplib.IMAP4_SSL(host)
        imap.login(user, password)
        return imap
    except imaplib.IMAP4.error as e:
        raise RuntimeError(f"IMAP login failed: {e}")

def select_folder(imap, folder):
    typ, data = imap.select(f'"{folder}"')
    if typ != "OK":
        raise RuntimeError(f"Cannot select folder '{folder}': {data[0].decode()}")
    return int(data[0])  # number of messages in folder

def fetch_unseen_ids(imap):
    typ, data = imap.search(None, "UNSEEN")
    if typ != "OK":
        raise RuntimeError("Failed to search for UNSEEN messages")
    ids = data[0].split()
    return ids

def process_message(imap, msg_id, out_dir, dry_run):
    typ, msg_data = imap.fetch(msg_id, "(RFC822)")
    if typ != "OK":
        logging.warning(f"Failed to fetch message {msg_id.decode()}")
        return

    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)

    subject = decode_str(msg.get("Subject", "(no subject)"))
    logging.info(f"Processing message ID {msg_id.decode()}: {subject}")

    saved_any = False
    for part in msg.walk():
        if part.get_content_maintype() == "multipart":
            continue
        disposition = part.get("Content-Disposition", "")
        if "attachment" not in disposition.lower():
            continue

        filename = part.get_filename()
        if filename:
            filename = decode_str(filename)
        else:
            filename = "attachment"

        filename = safe_filename(filename)
        path = out_dir / filename

        if dry_run:
            logging.info(f"[DRY RUN] Would save attachment to {path}")
        else:
            try:
                with open(path, "wb") as f:
                    f.write(part.get_payload(decode=True))
                logging.info(f"Saved attachment to {path}")
                saved_any = True
            except OSError as e:
                logging.error(f"Failed to write {path}: {e}")

    if not dry_run and saved_any:
        # Mark as Seen
        imap.store(msg_id, '+FLAGS', '\\Seen')

def ensure_dir(p):
    try:
        p.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise RuntimeError(f"Cannot create output directory {p}: {e}")

# ----------------------------------------------------------------------
# Main entry point
# ----------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Download attachments from unread IMAP emails.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--host", help="IMAP server hostname (env EMAIL_HOST)")
    parser.add_argument("--user", help="IMAP username (env EMAIL_USER)")
    parser.add_argument("--folder", default="INBOX", help="Mailbox folder to scan")
    parser.add_argument(
        "--output-dir",
        default="attachments",
        help="Directory to store downloaded attachments",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run without writing files or marking messages as read",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%H:%M:%S",
    )

    # Resolve configuration
    host = args.host or getenv("EMAIL_HOST")
    user = args.user or getenv("EMAIL_USER")
    password = getenv("EMAIL_PASS")  # required
    folder = args.folder
    out_dir = pathlib.Path(args.output_dir).expanduser().resolve()

    if not args.dry_run:
        ensure_dir(out_dir)

    try:
        imap = connect_imap(host, user, password)
    except RuntimeError as e:
        logging.error(e)
        sys.exit(1)

    try:
        select_folder(imap, folder)
        ids = fetch_unseen_ids(imap)
        if not ids:
            logging.info("No unread messages found.")
            return

        for msg_id in ids:
            try:
                process_message(imap, msg_id, out_dir, args.dry_run)
                # Be gentle with the server
                time.sleep(0.1)
            except Exception as exc:
                logging.error(f"Error processing {msg_id.decode()}: {exc}")

    finally:
        imap.logout()

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Unread Newsletter Email Cleaner

Scans an IMAP mailbox for unread messages that look like newsletters
and deletes them (or lists them with --dry-run).

Usage:
  python3 newsletter_cleaner.py [options]

Options:
  -h, --help            show this help message and exit
  --host HOST           IMAP server hostname (default: $EMAIL_IMAP_HOST or imap.gmail.com)
  --port PORT           IMAP server port (default: 993)
  --user USER           Email username (default: $EMAIL_USERNAME)
  --password PASS       Email password (default: $EMAIL_PASSWORD; if omitted you will be prompted)
  --folder FOLDER       Mailbox to scan (default: INBOX)
  --dry-run             Show which messages would be deleted without modifying the mailbox
"""

import argparse
import os
import sys
import imaplib
import getpass
import email
from email import policy

NEWSLETTER_KEYWORDS = {
    "from": ["newsletter", "news@", "updates@", "no-reply@", "mailer@", "digest@", "list@", "announcements@"],
    "subject": ["newsletter", "daily", "update", "digest", "summary", "bulletin", "highlights", "roundup"]
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Delete unread newsletter emails from an IMAP mailbox.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("--host", default=os.getenv("EMAIL_IMAP_HOST", "imap.gmail.com"),
                        help="IMAP server hostname")
    parser.add_argument("--port", type=int, default=993, help="IMAP server port")
    parser.add_argument("--user", default=os.getenv("EMAIL_USERNAME"),
                        help="Email username")
    parser.add_argument("--password", default=os.getenv("EMAIL_PASSWORD"),
                        help="Email password (will prompt if omitted)")
    parser.add_argument("--folder", default="INBOX", help="Mailbox folder to scan")
    parser.add_argument("--dry-run", action="store_true",
                        help="List messages that would be deleted without changing anything")
    return parser.parse_args()


def obtain_credentials(args):
    if not args.user:
        sys.exit("Error: Email username not provided (use --user or set EMAIL_USERNAME).")
    password = args.password
    if not password:
        password = getpass.getpass(prompt="Email password: ")
    return args.user, password


def connect_imap(host, port, user, password):
    try:
        imap = imaplib.IMAP4_SSL(host, port)
    except Exception as e:
        sys.exit(f"Error connecting to IMAP server {host}:{port}: {e}")

    try:
        imap.login(user, password)
    except imaplib.IMAP4.error as e:
        sys.exit(f"Login failed: {e}")

    return imap


def is_newsletter(msg):
    """Return True if the message looks like a newsletter."""
    from_hdr = msg.get("From", "").lower()
    subject_hdr = msg.get("Subject", "").lower()

    for kw in NEWSLETTER_KEYWORDS["from"]:
        if kw in from_hdr:
            return True
    for kw in NEWSLETTER_KEYWORDS["subject"]:
        if kw in subject_hdr:
            return True
    return False


def fetch_unseen_ids(imap, folder):
    typ, _ = imap.select(folder, readonly=False)
    if typ != "OK":
        sys.exit(f"Cannot select folder '{folder}'.")
    typ, data = imap.search(None, "UNSEEN")
    if typ != "OK":
        sys.exit("Failed to search for unseen messages.")
    ids = data[0].split()
    return ids


def fetch_headers(imap, msg_id):
    typ, data = imap.fetch(msg_id, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
    if typ != "OK" or not data or data[0] is None:
        return None
    raw = data[0][1]
    return email.message_from_bytes(raw, policy=policy.default)


def main():
    args = parse_args()
    user, password = obtain_credentials(args)

    imap = connect_imap(args.host, args.port, user, password)

    try:
        ids = fetch_unseen_ids(imap, args.folder)
        total_unseen = len(ids)
        if total_unseen == 0:
            print("No unread messages found.")
            return

        to_delete = []
        for msg_id in ids:
            hdr = fetch_headers(imap, msg_id)
            if hdr is None:
                continue
            if is_newsletter(hdr):
                to_delete.append((msg_id, hdr))

        if not to_delete:
            print(f"Found {total_unseen} unread messages, none matched newsletter patterns.")
            return

        print(f"Found {len(to_delete)} unread newsletter messages out of {total_unseen} unread total.")
        for msg_id, hdr in to_delete:
            date = hdr.get("Date", "unknown date")
            subject = hdr.get("Subject", "(no subject)")
            frm = hdr.get("From", "(no sender)")
            print(f"  ID {msg_id.decode()} | {date} | From: {frm} | Subject: {subject}")

        if args.dry_run:
            print("\nDry-run mode – no messages were deleted.")
            return

        # Perform deletion
        for msg_id, _ in to_delete:
            imap.store(msg_id, "+FLAGS", r"\Deleted")
        imap.expunge()
        print(f"\nDeleted {len(to_delete)} messages.")

    finally:
        imap.logout()


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Email Attachment Auto‑Saver

A tiny CLI tool that connects to an IMAP mailbox, finds unread messages that match
optional sender or subject filters, saves every attachment into a date‑based
folder and (optionally) marks the messages as read.

Usage example:
    python email_attachment_autosaver.py \
        --server imap.gmail.com \
        --folder ~/Downloads/attachments \
        --sender invoices@example.com \
        --subject receipt \
        --dry-run

All secrets (username, password, server) can be supplied via environment
variables (EMAIL_USER, EMAIL_PASS, IMAP_SERVER) so they are not hard‑coded.
"""

import argparse
import datetime
import email
import imaplib
import logging
import os
import pathlib
import sys
import traceback
from typing import List, Optional

# --------------------------------------------------------------------------- #
# Helper functions
# --------------------------------------------------------------------------- #

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Save attachments from unread emails to a dated folder."
    )
    parser.add_argument(
        "--server",
        help="IMAP server address (default: $IMAP_SERVER or imap.gmail.com).",
    )
    parser.add_argument(
        "--user",
        help="Mailbox username (default: $EMAIL_USER).",
    )
    parser.add_argument(
        "--password",
        help="Mailbox password (default: $EMAIL_PASS).",
    )
    parser.add_argument(
        "--folder",
        default="attachments",
        help="Base folder where attachments will be saved (default: ./attachments).",
    )
    parser.add_argument(
        "--sender",
        action="append",
        help="Email address to filter FROM. Can be used multiple times.",
    )
    parser.add_argument(
        "--subject",
        action="append",
        help="Keyword to search in SUBJECT. Can be used multiple times.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without writing files or marking messages.",
    )
    parser.add_argument(
        "--no-mark-read",
        action="store_true",
        help="Do not mark processed messages as read.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose output."
    )
    return parser.parse_args()


def get_credentials(args: argparse.Namespace) -> tuple:
    server = (
        args.server
        or os.getenv("IMAP_SERVER")
        or "imap.gmail.com"
    )
    user = args.user or os.getenv("EMAIL_USER")
    password = args.password or os.getenv("EMAIL_PASS")
    if not all([server, user, password]):
        missing = [n for n, v in [("server", server), ("user", user), ("password", password)] if not v]
        raise ValueError(f"Missing required credentials: {', '.join(missing)}")
    return server, user, password


def build_search_criteria(args: argparse.Namespace) -> List[bytes]:
    """Return a list suitable for imap.search()."""
    criteria = [b'UNSEEN']
    if args.sender:
        for s in args.sender:
            criteria.extend([b'FROM', s.encode()])
    if args.subject:
        for kw in args.subject:
            criteria.extend([b'SUBJECT', kw.encode()])
    return criteria


def decode_header_part(part) -> str:
    """Decode a possibly encoded header."""
    dh = email.header.decode_header(part)
    decoded = ''.join(
        (t.decode(enc or 'utf-8') if isinstance(t, bytes) else t)
        for t, enc in dh
    )
    return decoded


def get_email_date(msg: email.message.EmailMessage) -> datetime.date:
    """Parse the Date header into a datetime.date, fallback to today."""
    date_str = msg.get('Date')
    if not date_str:
        return datetime.date.today()
    try:
        parsed = email.utils.parsedate_to_datetime(date_str)
        return parsed.date()
    except Exception:
        return datetime.date.today()


def save_attachment(
    part: email.message.Message,
    dest_dir: pathlib.Path,
    dry_run: bool,
) -> None:
    filename = part.get_filename()
    if not filename:
        # generate a fallback name
        filename = f"attachment_{datetime.datetime.now().timestamp()}"
    filename = decode_header_part(filename)
    target_path = dest_dir / filename

    if dry_run:
        logging.info("[DRY‑RUN] Would save %s → %s", filename, target_path)
        return

    # Ensure the directory exists
    target_path.parent.mkdir(parents=True, exist_ok=True)

    payload = part.get_payload(decode=True)
    if payload is None:
        logging.warning("Attachment %s has no payload; skipping.", filename)
        return

    with open(target_path, "wb") as f:
        f.write(payload)
    logging.info("Saved %s", target_path)


def process_mailbox(
    imap: imaplib.IMAP4_SSL,
    args: argparse.Namespace,
) -> None:
    imap.select("INBOX")
    criteria = build_search_criteria(args)
    typ, data = imap.search(None, *criteria)
    if typ != "OK":
        raise RuntimeError(f"IMAP search failed: {typ}")

    msg_ids = data[0].split()
    if not msg_ids:
        logging.info("No matching unread messages found.")
        return

    base_folder = pathlib.Path(args.folder).expanduser().resolve()
    for raw_id in msg_ids:
        typ, msg_data = imap.fetch(raw_id, "(RFC822)")
        if typ != "OK":
            logging.error("Failed to fetch message %s", raw_id.decode())
            continue

        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        email_date = get_email_date(msg)
        dest_dir = base_folder / email_date.isoformat()

        logging.info(
            "Processing message %s – From: %s – Subject: %s",
            raw_id.decode(),
            decode_header_part(msg.get("From", "")),
            decode_header_part(msg.get("Subject", "")),
        )

        for part in msg.walk():
            if part.get_content_maintype() == "multipart":
                continue
            if part.get("Content-Disposition", "").strip().lower().startswith("attachment"):
                try:
                    save_attachment(part, dest_dir, args.dry_run)
                except Exception as exc:
                    logging.error("Failed to save attachment: %s", exc)

        if not args.dry_run and not args.no_mark_read:
            imap.store(raw_id, "+FLAGS", r"\Seen")
            logging.info("Marked message %s as read.", raw_id.decode())


def main() -> int:
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    try:
        server, user, password = get_credentials(args)
    except ValueError as e:
        logging.error(e)
        return 1

    try:
        with imaplib.IMAP4_SSL(server) as imap:
            imap.login(user, password)
            logging.info("Logged in to %s as %s", server, user)
            process_mailbox(imap, args)
            imap.logout()
    except imaplib.IMAP4.error as e:
        logging.error("IMAP error: %s", e)
        return 1
    except Exception:
        logging.error("Unexpected error:\n%s", traceback.format_exc())
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
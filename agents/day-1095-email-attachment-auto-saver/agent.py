#!/usr/bin/env python3
"""
Email Attachment Auto‑Saver

A tiny command‑line utility that connects to an IMAP mailbox, finds unread
messages that are older than a configurable number of days and have
attachments, and saves those attachments into a date‑based folder
(e.g. ``Attachments/2024-09-20/``).

Features
--------
* All configuration via command‑line arguments or environment variables.
* ``--dry-run`` mode prints what would be done without writing files.
* No external dependencies – only the Python standard library.
* Graceful error handling with clear messages.

Environment variables
---------------------
* ``EMAIL_USER`` – IMAP username (e‑mail address)
* ``EMAIL_PASS`` – IMAP password (or app‑specific password)
* ``EMAIL_IMAP_SERVER`` – IMAP server hostname (default: ``imap.gmail.com``)

Example
-------
$ EMAIL_USER=my@example.com EMAIL_PASS=secret ./email_attachment_saver.py --dry-run
"""
import argparse
import datetime
import email
import getpass
import imaplib
import os
import sys
import pathlib
import traceback
from email import policy
from email.utils import parsedate_to_datetime

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Save unread email attachments older than N days to a date‑based folder."
    )
    parser.add_argument(
        "--imap-server",
        default=os.getenv("EMAIL_IMAP_SERVER", "imap.gmail.com"),
        help="IMAP server hostname (default: %(default)s or EMAIL_IMAP_SERVER env).",
    )
    parser.add_argument(
        "--user",
        default=os.getenv("EMAIL_USER"),
        help="IMAP username (default: EMAIL_USER env).",
    )
    parser.add_argument(
        "--password",
        default=os.getenv("EMAIL_PASS"),
        help="IMAP password (default: EMAIL_PASS env).",
    )
    parser.add_argument(
        "--folder",
        default="Attachments",
        help="Base folder where attachments will be saved (default: %(default)s).",
    )
    parser.add_argument(
        "--older-than",
        type=int,
        default=1,
        metavar="DAYS",
        help="Consider only messages older than this many days (default: %(default)s).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without writing any files.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print debugging information to stderr.",
    )
    return parser.parse_args()


def log(msg: str, *, debug: bool = False):
    if debug:
        print(msg, file=sys.stderr)


def imap_connect(server: str, user: str, password: str, debug: bool = False) -> imaplib.IMAP4_SSL:
    try:
        imap = imaplib.IMAP4_SSL(server)
        imap.login(user, password)
        log(f"Logged in to {server} as {user}", debug=debug)
        return imap
    except imaplib.IMAP4.error as e:
        raise RuntimeError(f"IMAP login failed: {e}") from e


def build_search_criteria(older_than_days: int) -> str:
    # IMAP dates are in format DD-Mon-YYYY (e.g., 20-Sep-2024)
    cutoff_date = (datetime.datetime.now() - datetime.timedelta(days=older_than_days)).date()
    imap_date = cutoff_date.strftime("%d-%b-%Y")
    # UNSEEN messages received BEFORE the cutoff date
    return f'(UNSEEN BEFORE {imap_date})'


def save_attachment(part, base_folder: pathlib.Path, mail_date: datetime.datetime,
                    dry_run: bool, debug: bool):
    filename = part.get_filename()
    if not filename:
        # fallback to generic name
        filename = "attachment.bin"

    # Build date‑based folder (YYYY-MM-DD)
    date_folder = base_folder / mail_date.strftime("%Y-%m-%d")
    target_path = date_folder / filename

    if dry_run:
        print(f"[DRY‑RUN] Would save '{filename}' to '{target_path}'")
        return

    try:
        date_folder.mkdir(parents=True, exist_ok=True)
        with open(target_path, "wb") as f:
            f.write(part.get_payload(decode=True))
        print(f"Saved '{filename}' → '{target_path}'")
    except OSError as e:
        print(f"Failed to write '{target_path}': {e}", file=sys.stderr)


def process_mailbox(imap: imaplib.IMAP4_SSL, criteria: str,
                    base_folder: pathlib.Path, dry_run: bool, debug: bool):
    imap.select("INBOX")
    typ, data = imap.search(None, criteria)
    if typ != "OK":
        raise RuntimeError(f"IMAP search failed: {typ}")

    msg_nums = data[0].split()
    if not msg_nums:
        print("No matching messages found.")
        return

    print(f"Found {len(msg_nums)} unread message(s) matching criteria.")
    for num in msg_nums:
        typ, msg_data = imap.fetch(num, "(RFC822)")
        if typ != "OK":
            print(f"Failed to fetch message {num.decode()}: {typ}", file=sys.stderr)
            continue

        raw_email = msg_data[0][1]
        try:
            msg = email.message_from_bytes(raw_email, policy=policy.default)
        except Exception as e:
            print(f"Failed to parse message {num.decode()}: {e}", file=sys.stderr)
            continue

        # Determine the message's date (fallback to now if unparsable)
        try:
            mail_date = parsedate_to_datetime(msg["Date"])
        except Exception:
            mail_date = datetime.datetime.now()
            log(f"Could not parse Date header for message {num.decode()}, using now.", debug=debug)

        attachment_found = False
        for part in msg.iter_attachments():
            disposition = part.get_content_disposition()
            if disposition == "attachment":
                attachment_found = True
                save_attachment(part, base_folder, mail_date, dry_run, debug)

        if not attachment_found:
            log(f"Message {num.decode()} has no attachments.", debug=debug)


def main():
    args = parse_args()

    if not args.user:
        args.user = input("IMAP username: ")
    if not args.password:
        args.password = getpass.getpass("IMAP password: ")

    base_folder = pathlib.Path(args.folder).expanduser().resolve()

    try:
        imap = imap_connect(args.imap_server, args.user, args.password, debug=args.debug)
        criteria = build_search_criteria(args.older_than)
        log(f"IMAP search criteria: {criteria}", debug=args.debug)
        process_mailbox(imap, criteria, base_folder, args.dry_run, args.debug)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if args.debug:
            traceback.print_exc()
        sys.exit(1)
    finally:
        try:
            imap.logout()
        except Exception:
            pass


if __name__ == "__main__":
    main()
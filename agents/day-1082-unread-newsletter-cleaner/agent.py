#!/usr/bin/env python3
"""
Unread Newsletter Cleaner

A small CLI tool that connects to an IMAP mailbox, finds unread newsletter
messages (based on common headers and keywords) and optionally deletes them.
Useful for keeping an inbox tidy when daily newsletters pile up.

Usage example:
    python unread_newsletter_cleaner.py \
        --host imap.gmail.com --user my.email@example.com \
        --dry-run

All secrets are read from environment variables (e.g. EMAIL_PASSWORD) or
prompted securely if not provided.
"""

import argparse
import os
import sys
import imaplib
import email
import getpass
import traceback

# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Delete unread newsletter emails from an IMAP mailbox."
    )
    parser.add_argument(
        "--host", required=True, help="IMAP server hostname (e.g. imap.gmail.com)."
    )
    parser.add_argument(
        "--port", type=int, default=993, help="IMAP server port (default: 993)."
    )
    parser.add_argument(
        "--user", required=True, help="Mailbox username / email address."
    )
    parser.add_argument(
        "--password",
        help=(
            "Mailbox password. If omitted, read from EMAIL_PASSWORD env var or "
            "prompted interactively."
        ),
    )
    parser.add_argument(
        "--mailbox", default="INBOX", help="Mailbox/folder to scan (default: INBOX)."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be deleted without actually removing any messages.",
    )
    parser.add_argument(
        "--max",
        type=int,
        default=0,
        help="Maximum number of messages to process (0 = no limit).",
    )
    return parser.parse_args()


def get_password(cli_password: str | None) -> str:
    if cli_password:
        return cli_password
    env_pw = os.getenv("EMAIL_PASSWORD")
    if env_pw:
        return env_pw
    return getpass.getpass("IMAP password: ")


def connect_imap(host: str, port: int, user: str, password: str) -> imaplib.IMAP4_SSL:
    try:
        imap = imaplib.IMAP4_SSL(host, port)
        imap.login(user, password)
        return imap
    except imaplib.IMAP4.error as exc:
        sys.exit(f"IMAP login failed: {exc}")
    except Exception as exc:
        sys.exit(f"Unable to connect to IMAP server: {exc}")


def is_newsletter(msg: email.message.Message) -> bool:
    """
    Heuristic to decide whether a message is a newsletter.
    Checks for:
        - Presence of List-Unsubscribe header
        - Subject or From containing the word "newsletter"
        - Sender domain containing common newsletter providers (e.g., mailchimp)
    """
    # List-Unsubscribe header is a strong indicator
    if msg.get("List-Unsubscribe"):
        return True

    subject = (msg.get("Subject") or "").lower()
    if "newsletter" in subject:
        return True

    frm = (msg.get("From") or "").lower()
    if "newsletter" in frm:
        return True

    # Simple domain heuristics
    newsletter_domains = ["mailchimp.com", "sendgrid.net", "constantcontact.com", "mailerlite.com"]
    for dom in newsletter_domains:
        if dom in frm:
            return True

    return False


def fetch_unseen_ids(imap: imaplib.IMAP4_SSL, mailbox: str) -> list[bytes]:
    typ, _ = imap.select(mailbox, readonly=False)
    if typ != "OK":
        sys.exit(f"Cannot select mailbox '{mailbox}'.")
    typ, data = imap.search(None, "UNSEEN")
    if typ != "OK":
        sys.exit("Failed to search for unseen messages.")
    # data is a list with a single bytes object containing space-separated ids
    ids = data[0].split()
    return ids


def process_messages(
    imap: imaplib.IMAP4_SSL,
    ids: list[bytes],
    dry_run: bool,
    max_count: int,
) -> tuple[int, int]:
    """
    Returns (total_unread, deleted_count)
    """
    total_unread = len(ids)
    deleted = 0
    processed = 0

    for msg_id in ids:
        if max_count and processed >= max_count:
            break
        try:
            typ, data = imap.fetch(msg_id, "(RFC822)")
            if typ != "OK":
                print(f"Warning: Could not fetch message {msg_id.decode()}. Skipping.")
                continue

            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)

            if is_newsletter(msg):
                subject = msg.get("Subject", "(no subject)")
                print(f"[{'DRY' if dry_run else 'DEL'}] Newsletter found: {subject!r}")
                if not dry_run:
                    imap.store(msg_id, "+FLAGS", r"\\Deleted")
                    deleted += 1
            else:
                # Not a newsletter; leave untouched
                pass

            processed += 1
        except Exception as exc:
            print(f"Error processing message {msg_id.decode()}: {exc}")
            if dry_run:
                continue
            else:
                traceback.print_exc()
    if not dry_run and deleted:
        imap.expunge()
    return total_unread, deleted


def main() -> None:
    args = parse_args()
    password = get_password(args.password)

    imap = connect_imap(args.host, args.port, args.user, password)

    try:
        ids = fetch_unseen_ids(imap, args.mailbox)
        if not ids:
            print("No unread messages found.")
            return

        print(f"Found {len(ids)} unread message(s) in '{args.mailbox}'.")
        total, deleted = process_messages(
            imap,
            ids,
            dry_run=args.dry_run,
            max_count=args.max,
        )
        print("-" * 40)
        print(f"Total unread examined: {total}")
        if args.dry_run:
            print(f"Newsletters that would be deleted: {deleted}")
        else:
            print(f"Newsletters deleted: {deleted}")
    finally:
        try:
            imap.logout()
        except Exception:
            pass


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Monthly Bank Statement Downloader & Organizer

Downloads the latest bank statement PDF (either from a Gmail mailbox or directly
from a bank web portal) and stores it as “YYYY-MM-<BankName>.pdf”.

Features
--------
* Single‑file script, standard library only (optional `requests` support).
* CLI via argparse with a helpful ``--help``.
* ``--dry-run`` prints what would be done without writing files.
* All secrets are read from environment variables; no hard‑coded credentials.
* Graceful error handling with clear messages.
* Works on Python 3.8+.

Usage examples
--------------
# Download from Gmail (requires GMAIL_USER and GMAIL_APP_PASSWORD)
python downloader.py --source gmail --output-dir ~/Statements

# Download from a bank portal (requires BANK_URL, BANK_USER, BANK_PASS, BANK_NAME)
python downloader.py --source bank --output-dir ~/Statements

# Show actions without writing files
python downloader.py --source gmail --dry-run
"""

import argparse
import datetime
import email
import imaplib
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple

# ``requests`` is optional – we import lazily only if needed.
_requests = None


def _import_requests():
    global _requests
    if _requests is None:
        try:
            import requests as _requests  # type: ignore
        except Exception as exc:
            raise RuntimeError(
                "The 'requests' library is required for the 'bank' source. "
                "Install it with 'pip install requests'." 
            ) from exc
    return _requests


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download the latest bank statement PDF and rename it."
    )
    parser.add_argument(
        "--source",
        choices=["gmail", "bank"],
        required=True,
        help="Where to fetch the statement from.",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory where the PDF will be saved (default: current directory).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without writing any files.",
    )
    parser.add_argument(
        "--since",
        type=lambda s: datetime.datetime.strptime(s, "%Y-%m-%d"),
        default=None,
        help="Only consider statements dated on/after this date (YYYY-MM-DD).",
    )
    return parser.parse_args()


# --------------------------------------------------------------------------- #
# Gmail helper functions
# --------------------------------------------------------------------------- #
def _connect_gmail(user: str, password: str) -> imaplib.IMAP4_SSL:
    try:
        imap = imaplib.IMAP4_SSL("imap.gmail.com")
        imap.login(user, password)
        return imap
    except imaplib.IMAP4.error as exc:
        raise RuntimeError(f"Gmail login failed: {exc}") from exc


def _search_statement_emails(
    imap: imaplib.IMAP4_SSL, since: Optional[datetime.datetime]
) -> list[bytes]:
    imap.select("INBOX")
    criteria = '(HASATTACHMENT "PDF")'  # simple heuristic
    if since:
        criteria = f'(SINCE "{since.strftime("%d-%b-%Y")}" {criteria})'
    typ, data = imap.search(None, criteria)
    if typ != "OK":
        raise RuntimeError("Failed to search Gmail inbox.")
    return data[0].split()


def _extract_pdf_from_email(
    imap: imaplib.IMAP4_SSL, uid: bytes
) -> Tuple[bytes, str, datetime.datetime]:
    typ, msg_data = imap.fetch(uid, "(RFC822)")
    if typ != "OK":
        raise RuntimeError(f"Failed to fetch email UID {uid!r}.")
    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)

    # Determine email date
    date_tuple = email.utils.parsedate_tz(msg["Date"])
    if date_tuple is None:
        raise RuntimeError("Unable to parse email date.")
    email_dt = datetime.datetime.fromtimestamp(
        email.utils.mktime_tz(date_tuple)
    )

    # Find the first PDF attachment
    for part in msg.walk():
        if part.get_content_maintype() == "multipart":
            continue
        if part.get("Content-Disposition") is None:
            continue
        filename = part.get_filename()
        if filename and filename.lower().endswith(".pdf"):
            payload = part.get_payload(decode=True)
            # Derive a bank name from the sender if possible
            bank_name = _guess_bank_name(msg.get("From", "Bank"))
            return payload, bank_name, email_dt
    raise RuntimeError("No PDF attachment found in the email.")


def _guess_bank_name(sender: str) -> str:
    # Very naive extraction: take the domain part before the first dot.
    match = re.search(r"@([\w-]+)", sender)
    if not match:
        return "Bank"
    domain = match.group(1)
    return domain.split(".")[0].title()


def download_from_gmail(
    output_dir: Path, dry_run: bool, since: Optional[datetime.datetime]
) -> None:
    user = os.getenv("GMAIL_USER")
    password = os.getenv("GMAIL_APP_PASSWORD")
    if not user or not password:
        raise RuntimeError(
            "Environment variables GMAIL_USER and GMAIL_APP_PASSWORD must be set."
        )

    imap = _connect_gmail(user, password)
    try:
        uids = _search_statement_emails(imap, since)
        if not uids:
            print("No statement emails found.", file=sys.stderr)
            return

        # Choose the newest email (by UID order)
        latest_uid = uids[-1]
        pdf_bytes, bank_name, email_dt = _extract_pdf_from_email(imap, latest_uid)

        filename = f"{email_dt:%Y-%m}-{bank_name}.pdf"
        dest_path = output_dir / filename

        if dry_run:
            print(f"[DRY RUN] Would save: {dest_path} ({len(pdf_bytes)} bytes)")
        else:
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with open(dest_path, "wb") as f:
                f.write(pdf_bytes)
            print(f"Saved statement to: {dest_path}")

    finally:
        imap.logout()


# --------------------------------------------------------------------------- #
# Bank portal helper functions (uses requests)
# --------------------------------------------------------------------------- #
def download_from_bank(
    output_dir: Path, dry_run: bool, since: Optional[datetime.datetime]
) -> None:
    requests = _import_requests()

    base_url = os.getenv("BANK_URL")
    user = os.getenv("BANK_USER")
    password = os.getenv("BANK_PASS")
    bank_name = os.getenv("BANK_NAME", "Bank")

    if not all([base_url, user, password]):
        raise RuntimeError(
            "Environment variables BANK_URL, BANK_USER, BANK_PASS must be set."
        )

    sess = requests.Session()

    # ------------------------------------------------------------------- #
    # 1) Login – the exact payload depends on the bank, but we use a common
    #    pattern. Adjust as needed for a particular institution.
    # ------------------------------------------------------------------- #
    login_url = f"{base_url.rstrip('/')}/login"
    login_payload = {"username": user, "password": password}
    resp = sess.post(login_url, data=login_payload, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(f"Login failed (status {resp.status_code}).")

    # ------------------------------------------------------------------- #
    # 2) Request the list of statements – we assume a JSON endpoint that
    #    returns objects with 'date' (ISO) and 'download_url'.
    # ------------------------------------------------------------------- #
    statements_url = f"{base_url.rstrip('/')}/api/statements"
    resp = sess.get(statements_url, timeout=30)
    if resp.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch statements list (status {resp.status_code})."
        )
    try:
        data = resp.json()
    except ValueError as exc:
        raise RuntimeError("Bank API did not return valid JSON.") from exc

    if not isinstance(data, list) or not data:
        raise RuntimeError("No statements returned by the bank API.")

    # Filter by date if needed
    def _parse_date(s):
        return datetime.datetime.fromisoformat(s)

    if since:
        data = [
            stmt for stmt in data if _parse_date(stmt["date"]).date() >= since.date()
        ]
        if not data:
            print("No statements newer than the given date.", file=sys.stderr)
            return

    # Pick the most recent statement
    latest_stmt = max(data, key=lambda d: _parse_date(d["date"]))
    stmt_date = _parse_date(latest_stmt["date"])
    download_url = latest_stmt["download_url"]

    # ------------------------------------------------------------------- #
    # 3) Download the PDF
    # ------------------------------------------------------------------- #
    resp = sess.get(download_url, timeout=30)
    if resp.status_code != 200 or "application/pdf" not in resp.headers.get(
        "Content-Type", ""
    ):
        raise RuntimeError("Failed to download the PDF statement.")

    pdf_bytes = resp.content
    filename = f"{stmt_date:%Y-%m}-{bank_name}.pdf"
    dest_path = output_dir / filename

    if dry_run:
        print(f"[DRY RUN] Would save: {dest_path} ({len(pdf_bytes)} bytes)")
    else:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with open(dest_path, "wb") as f:
            f.write(pdf_bytes)
        print(f"Saved statement to: {dest_path}")


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #
def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir).expanduser().resolve()

    try:
        if args.source == "gmail":
            download_from_gmail(output_dir, args.dry_run, args.since)
        elif args.source == "bank":
            download_from_bank(output_dir, args.dry_run, args.since)
        else:
            raise RuntimeError(f"Unsupported source: {args.source}")
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
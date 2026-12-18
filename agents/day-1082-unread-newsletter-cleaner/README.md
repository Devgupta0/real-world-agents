# Unread Newsletter Cleaner  

A lightweight CLI tool that connects to an IMAP mailbox, scans unread messages for typical newsletter characteristics, and (optionally) deletes them. Keep your inbox tidy without manually hunting down daily newsletters you never read.

---  

## The problem  

- **Inbox overload** – Daily newsletters pile up in the *Unread* view, pushing important mail out of sight.  
- **Wasted storage** – Unopened newsletters can consume a significant amount of mailbox quota.  
- **Time‑consuming cleanup** – Manually selecting and deleting dozens of newsletters each week is tedious.

The Unread Newsletter Cleaner automates this cleanup, letting you focus on the messages that matter.

---  

## How it works  

1. **Connect** to an IMAP server using `imaplib` (TLS‑encrypted by default).  
2. **Search** the selected mailbox (default `INBOX`) for messages flagged `UNSEEN`.  
3. **Heuristic detection** – Each unseen message is parsed with the `email` module and examined for:
   * Presence of a `List-Unsubscribe` header (strong indicator).  
   * The word *newsletter* in the `Subject` or `From` fields.  
   * Known newsletter‑service domains (`mailchimp.com`, `sendgrid.net`, `constantcontact.com`, `mailerlite.com`).  
4. **Report** matching messages.  
5. **Delete** (or just list, when `--dry-run` is used) the identified newsletters and expunge them from the mailbox.

All credentials are read from the `EMAIL_PASSWORD` environment variable, a CLI flag, or a secure prompt, so no password is stored in source code.

---  

## Usage  

```bash
# Basic dry‑run (no deletions) against Gmail
python unread_newsletter_cleaner.py \
    --host imap.gmail.com \
    --user my.email@example.com \
    --dry-run
```

```bash
# Real deletion, limiting to the first 50 unread messages
python unread_newsletter_cleaner.py \
    --host imap.gmail.com \
    --user my.email@example.com \
    --max 50
```

```bash
# Use a custom mailbox/folder and explicit password via env var
export EMAIL_PASSWORD='mySecretPass'
python unread_newsletter_cleaner.py \
    --host imap.mail.yahoo.com \
    --user my.email@yahoo.com \
    --mailbox "Newsletters"
```

```bash
# Full command line with all optional flags
python unread_newsletter_cleaner.py \
    --host imap.example.org \
    --port 993 \
    --user user@example.org \
    --password SuperSecret123 \
    --mailbox INBOX \
    --max 0 \
    --dry-run
```

**Flag summary**

| Flag | Description |
|------|-------------|
| `--host` | IMAP server hostname (required) |
| `--port` | IMAP port (default `993`) |
| `--user` | Email address / username (required) |
| `--password` | Password (optional – falls back to `EMAIL_PASSWORD` or interactive prompt) |
| `--mailbox` | Mailbox/folder to scan (default `INBOX`) |
| `--dry-run` | Show what would be deleted without actually removing messages |
| `--max` | Maximum number of unread messages to process (`0` = no limit) |

---  

## Requirements  

- Python 3.9+  
- Standard library modules only: `argparse`, `os`, `sys`, `imaplib`, `email`, `getpass`, `traceback`  
- An IMAP‑compatible email account (Gmail, Outlook, Yahoo, custom server, etc.)  

Install Python if it isn’t already available, then run the script directly – no external packages are needed.

---  

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **More sophisticated classification** | Use `spamassassin`‑style rules, Bayesian filtering, or a small ML model to improve newsletter detection accuracy. |
| **Batch actions** | Add `--move-to <folder>` to relocate newsletters instead of deleting them, preserving an archive. |
| **Schedule with cron / task scheduler** | Wrap the script in a systemd timer, Windows Task Scheduler, or GitHub Action for automatic periodic cleanup. |
| **Logging** | Write a JSON or CSV log of processed messages (IDs, subjects, actions) for audit trails. |
| **GUI / TUI front‑end** | Provide a simple `curses` interface or a tiny web UI to preview matches before committing deletions. |
| **Multi‑account support** | Accept a configuration file (`YAML`/`JSON`) with multiple account definitions and iterate over them. |
| **Integration with email clients** | Export the list of deleted IDs to an `mbox`/`eml` file for import into Thunderbird, Outlook, etc. |
| **Parallel processing** | Use `asyncio` or threads to fetch and evaluate messages concurrently for very large inboxes. |

Feel free to fork the repository and add any of the above features (or your own) – the code is deliberately kept simple to encourage experimentation. Happy cleaning!
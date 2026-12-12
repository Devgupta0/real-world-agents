# Email Attachment Auto‑Saver  

A tiny CLI tool that connects to an IMAP mailbox, finds unread messages that match optional sender or subject filters, saves every attachment into a date‑based folder and (optionally) marks the messages as read.

---  

## The problem  

Every day dozens (or hundreds) of emails arrive. Important files—receipts, invoices, contracts—often get buried and are later impossible to locate quickly. Manually opening each message, downloading the attachment, and moving it to the right folder is tedious and error‑prone.

**Email Attachment Auto‑Saver** solves this by automatically pulling attachments from unread messages that match your criteria and storing them in a tidy, date‑structured directory tree.

---  

## How it works  

1. **Connect** to an IMAP server (default `imap.gmail.com`).  
2. **Search** the INBOX for **UNSEEN** messages. Optional filters:  
   * `FROM` address(es) (`--sender`)  
   * Subject keyword(s) (`--subject`)  
3. For each matching message:  
   * Parse the `Date` header → creates a folder `YYYY‑MM‑DD` inside the base folder you specify.  
   * Walk through the MIME parts, detect attachments, decode their filenames, and write the payload to the destination folder.  
   * If not in dry‑run mode, optionally mark the message as **read** (`\Seen`).  
4. Log progress (verbose mode optional) and gracefully handle missing payloads, encoding quirks, or connection errors.

---  

## Usage  

```bash
# Basic call – credentials taken from environment variables
python email_attachment_autosaver.py \
    --folder ~/Downloads/attachments
```

### Full example with filters and a dry run  

```bash
python email_attachment_autosaver.py \
    --server imap.gmail.com \
    --user my.email@gmail.com \
    --password mySecretPassword \
    --folder ~/Downloads/attachments \
    --sender invoices@example.com \
    --sender billing@another.com \
    --subject receipt \
    --subject invoice \
    --dry-run \
    --verbose
```

### Using environment variables (recommended)  

```bash
export EMAIL_USER="my.email@gmail.com"
export EMAIL_PASS="mySecretPassword"
export IMAP_SERVER="imap.gmail.com"

python email_attachment_autosaver.py \
    --folder ~/Attachments \
    --sender invoices@example.com \
    --subject "Monthly Report"
```

### Flags reference  

| Flag | Description |
|------|-------------|
| `--server` | IMAP server address (default from `$IMAP_SERVER` or `imap.gmail.com`). |
| `--user` | Mailbox username (default from `$EMAIL_USER`). |
| `--password` | Mailbox password (default from `$EMAIL_PASS`). |
| `--folder` | Base directory where attachments will be saved (default `./attachments`). |
| `--sender` | Email address to filter `FROM`. Can be repeated. |
| `--subject` | Keyword to search in `SUBJECT`. Can be repeated. |
| `--dry-run` | Show what would be done without writing files or marking messages. |
| `--no-mark-read` | Keep messages UNSEEN after processing. |
| `-v, --verbose` | Enable detailed logging. |

---  

## Requirements  

| Dependency | Minimum version |
|------------|-----------------|
| Python | 3.7+ (uses `pathlib`, `email.utils`, f‑strings) |
| `imaplib` (standard library) | – |
| `email` (standard library) | – |
| `argparse`, `logging`, `os`, `sys`, `datetime`, `pathlib` | – |

*No external packages are required.*  

### Install (if you want a virtual environment)

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
# No extra pip packages needed
```

---  

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **OAuth2 authentication** | Use Gmail’s OAuth2 flow instead of storing plain passwords. |
| **Multiple folders** | Allow specifying a different destination folder per sender or subject pattern. |
| **Archive mode** | After processing, move the email to a separate “Processed” IMAP folder. |
| **Attachment type filter** | Skip non‑PDF/Excel files, or only keep specific MIME types. |
| **Email body parsing** | Extract attachment URLs from the body and download them as well. |
| **Scheduler integration** | Deploy as a systemd timer, cron job, or GitHub Action for periodic runs. |
| **GUI/WEB front‑end** | Tiny Flask or Electron wrapper for users who prefer a visual interface. |
| **Checksum & duplicate detection** | Compute SHA‑256 of each attachment and avoid saving identical files twice. |
| **Notification hook** | Send a Slack/Discord message or email summary after each run. |

Feel free to fork, tweak, and adapt the script to your workflow! 🚀
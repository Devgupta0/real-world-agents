# Email Attachment Archiver  

A tiny CLI tool that connects to an IMAP mailbox, scans unread messages in a
specified folder and downloads every attachment to a local directory.  
Great for rescuing receipts, tickets, PDFs, or any important files that would
otherwise be lost in an overflowing inbox.

---  

## The Problem  

* Important attachments get buried in a busy inbox.  
* Over time the mailbox overflows, making it hard to locate receipts, tickets,
  or documents later.  
* Manually opening each unread message to save attachments is tedious and error‑prone.

**Email Attachment Archiver** solves this by automatically pulling every
attachment from *unread* messages and storing them in a tidy folder on your
machine.

---  

## How It Works  

1. **Connect** to an IMAP server using SSL (`imaplib.IMAP4_SSL`).  
2. **Select** a mailbox folder (default: `INBOX`).  
3. **Search** for messages flagged as `UNSEEN`.  
4. For each message:  
   * Parse the RFC‑822 payload with the standard `email` package.  
   * Detect parts whose `Content‑Disposition` contains “attachment”.  
   * Decode any RFC2047‑encoded filenames.  
   * Sanitize the filename, prepend a timestamp to avoid collisions, and write
     the binary payload to the output directory.  
   * If the run is not a dry‑run, mark the message as `\Seen` after a successful
     save.  
5. Log progress and errors to the console.  

All of this is done with **only the Python standard library**, so no extra
dependencies are required.

---  

## Usage  

```bash
# Basic run – credentials are taken from environment variables
EMAIL_HOST=imap.example.com EMAIL_USER=john@example.com EMAIL_PASS=secret \
python email_archiver.py
```

### Command‑line options  

| Option | Description | Example |
|--------|-------------|---------|
| `--host HOST` | IMAP server hostname (overrides `EMAIL_HOST`) | `--host imap.gmail.com` |
| `--user USER` | IMAP username (overrides `EMAIL_USER`) | `--user john.doe@gmail.com` |
| `--folder FOLDER` | Mailbox folder to scan (default: `INBOX`) | `--folder "Receipts"` |
| `--output-dir DIR` | Directory where attachments are saved (default: `./attachments`) | `--output-dir ~/mail_attachments` |
| `--dry-run` | Perform all steps except writing files or marking messages as read | `--dry-run` |
| `-h, --help` | Show help and exit | `-h` |

#### Real‑world examples  

```bash
# Save all unread attachments from the default INBOX
python email_archiver.py

# Use a custom folder and output location
python email_archiver.py --folder "Tickets" --output-dir ~/my_tickets

# Run a dry‑run to see what would be saved
python email_archiver.py --dry-run

# Override environment variables with CLI arguments
python email_archiver.py --host imap.mail.yahoo.com --user myname@yahoo.com
```

---  

## Requirements  

* **Python ≥ 3.8** (tested with 3.8–3.12)  
* No third‑party packages – everything relies on the standard library (`imaplib`,
  `email`, `argparse`, `pathlib`, etc.).  
* An IMAP account with a username/password that can log in via SSL.  

Set the following environment variables **or** pass them on the command line:

```bash
export EMAIL_HOST=imap.example.com
export EMAIL_USER=your_user
export EMAIL_PASS=your_password
```

---  

## Ideas to Extend  

| Idea | Description |
|------|-------------|
| **OAuth2 support** | Use `imaplib.IMAP4_SSL` with an OAuth2 token for providers like Gmail that no longer accept plain passwords. |
| **Attachment filtering** | Add `--include` / `--exclude` regexes to only download PDFs, images, etc. |
| **Date range selection** | Allow `--since` / `--before` flags to limit processing to recent messages. |
| **Parallel fetching** | Use `concurrent.futures.ThreadPoolExecutor` to speed up large mailboxes. |
| **Archive to cloud storage** | After saving locally, automatically upload to S3, Google Drive, or Dropbox. |
| **Logging to file** | Add `--log-file` option with rotating file handler for long‑term audit trails. |
| **Web UI / Dashboard** | Tiny Flask (or FastAPI) front‑end to trigger runs, view stats, and browse saved files. |
| **Delete or move processed emails** | After successful download, move the message to a “Processed” folder instead of just marking it as Seen. |
| **Config file** | Support a YAML/JSON config file for complex setups (multiple accounts, folders, etc.). |

Feel free to fork the repo, add features, and share improvements! 🎉
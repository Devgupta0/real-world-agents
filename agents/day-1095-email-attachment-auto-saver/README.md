# Email Attachment Auto‑Saver  

A tiny command‑line utility that connects to an IMAP mailbox, finds **unread** messages older than a configurable number of days that contain attachments, and saves those attachments into a **date‑based folder** (e.g. `Attachments/2024-09-20/`).  

---  

## The problem  

Important files that arrive by email often get lost in a crowded inbox:

* Attachments are buried among dozens or hundreds of messages.  
* Unread messages are easy to overlook, especially when you’re busy.  
* Missing a deadline or a document because you can’t locate the attachment is costly.

The Email Attachment Auto‑Saver automates the “go‑through‑my‑inbox‑and‑download‑everything” step, guaranteeing that every attachment you haven’t yet opened is safely stored on disk for later reference.

---  

## How it works  

1. **Connect** to an IMAP server using credentials supplied via command‑line arguments or environment variables.  
2. **Search** the `INBOX` for messages that are  
   * **UNSEEN** (still unread) **AND**  
   * Received **before** a cutoff date (`--older-than` days).  
3. For each matching message:  
   * Parse the email with the standard library (`email` module).  
   * Determine the message’s `Date` header (fallback to “now” if it can’t be parsed).  
   * Iterate over all MIME parts that have a `Content‑Disposition: attachment`.  
   * Save each attachment into `BASE_FOLDER/YYYY‑MM‑DD/filename.ext`.  
4. **Dry‑run** mode (`--dry-run`) prints the actions without touching the filesystem.  
5. Errors (login failures, parsing problems, I/O issues) are reported cleanly to `stderr` while the script continues processing the rest of the mailbox.

All of this is done **without any third‑party dependencies** – only the Python standard library.

---  

## Usage  

```bash
# Basic run (credentials taken from env vars)
EMAIL_USER=my@example.com EMAIL_PASS=supersecret ./email_attachment_saver.py
```

```bash
# Specify a custom IMAP server and destination folder
./email_attachment_saver.py \
    --imap-server imap.mail.yahoo.com \
    --folder ~/SavedMailAttachments \
    --older-than 3
```

```bash
# Dry‑run to see what would happen (no files written)
EMAIL_USER=my@example.com EMAIL_PASS=supersecret ./email_attachment_saver.py --dry-run
```

```bash
# Enable verbose debugging output
./email_attachment_saver.py --debug
```

### All available flags

| Flag | Description | Default |
|------|-------------|---------|
| `--imap-server` | IMAP host (overrides `EMAIL_IMAP_SERVER`) | `imap.gmail.com` |
| `--user` | IMAP username (overrides `EMAIL_USER`) | *required* |
| `--password` | IMAP password (overrides `EMAIL_PASS`) | *required* |
| `--folder` | Base directory for saved attachments | `Attachments` |
| `--older-than DAYS` | Only process messages older than *N* days | `1` |
| `--dry-run` | Show actions without writing files | *off* |
| `--debug` | Print debug information to `stderr` | *off* |

If `--user` or `--password` are omitted, the script will prompt you interactively.

---  

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.8+ | Uses `pathlib`, `email.policy`, and f‑strings |
| Internet access to the IMAP server | Needed to fetch messages |
| Valid IMAP credentials (username/password or app‑specific password) | Authentication |
| No external Python packages | The script only imports from the standard library |

---  

## Ideas to extend  

1. **Mark messages as read / move them** after processing to avoid re‑downloading.  
2. **Support multiple mailboxes** (e.g., `INBOX/Projects`) via an additional `--mailbox` argument.  
3. **Add a `--max-size` filter** to skip huge attachments you don’t want to store automatically.  
4. **Integrate with cloud storage** (e.g., upload to Google Drive, Dropbox) after saving locally.  
5. **Schedule with cron / systemd timers** for continuous background operation.  
6. **Add a simple SQLite index** to keep track of which message IDs have already been handled, making the script idempotent even if you run it with overlapping date ranges.  
7. **Support TLS verification options** for self‑signed mail servers.  
8. **Provide a JSON/YAML config file** to avoid long command lines for repeated runs.  

Feel free to fork, tweak, and share your improvements! Happy automating.
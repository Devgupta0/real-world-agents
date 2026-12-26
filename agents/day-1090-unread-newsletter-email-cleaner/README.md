# Unread Newsletter Email Cleaner  

A tiny command‑line utility that scans your IMAP mailbox for **unread** messages that look like newsletters and removes them (or just lists them with a dry‑run). Keep your inbox tidy without losing the important stuff.

---

## The problem  

Every day dozens of newsletters, updates, and digests land in the inbox.  
Because they’re unread, they clutter the view and push important messages down the list, making it hard to find what really matters.

---

## How it works  

1. **Connect** to an IMAP server using credentials supplied via command‑line arguments or environment variables.  
2. **Select** the target mailbox folder (default: `INBOX`).  
3. **Search** for all `UNSEEN` (unread) messages.  
4. **Fetch** only the `From`, `Subject`, and `Date` headers for each candidate – no body download, so it’s fast and bandwidth‑friendly.  
5. **Detect newsletters** by looking for a set of common keywords in the `From` and `Subject` headers (e.g., “newsletter”, “digest”, “no‑reply@”).  
6. **Report** the matches. In dry‑run mode it only prints what would be deleted.  
7. **Delete** the matched messages by flagging them `\Deleted` and expunging the mailbox (when not in dry‑run).  

All of this is done with Python’s standard library (`imaplib`, `email`, `getpass`, …) – no external dependencies.

---

## Usage  

```bash
# Show help
python3 newsletter_cleaner.py --help
```

### Basic run (password will be prompted)

```bash
python3 newsletter_cleaner.py --user you@example.com
```

### Using environment variables  

```bash
export EMAIL_IMAP_HOST=imap.gmail.com
export EMAIL_USERNAME=you@example.com
export EMAIL_PASSWORD=supersecret
python3 newsletter_cleaner.py
```

### Scan a different folder  

```bash
python3 newsletter_cleaner.py --user you@example.com --folder "Newsletters"
```

### Dry‑run – see what would be deleted  

```bash
python3 newsletter_cleaner.py --user you@example.com --dry-run
```

### Full example with all options  

```bash
python3 newsletter_cleaner.py \
    --host imap.mail.yahoo.com \
    --port 993 \
    --user you@example.com \
    --password secret123 \
    --folder INBOX \
    --dry-run
```

*If `--password` is omitted the script securely prompts for it.*

---

## Requirements  

- **Python 3.8+** (the script uses the modern `email.policy` API)  
- Access to the IMAP server of the mailbox you want to clean  
- Network connectivity to the IMAP host (usually port 993 for SSL)  

No third‑party packages are needed; everything lives in the Python standard library.

---

## Ideas to extend  

| Feature | Description |
|---------|-------------|
| **Whitelist / Blacklist** | Add a configurable list of senders or subject patterns to *always keep* or *always delete*. |
| **Config file** | Load options (host, user, keywords, etc.) from a `yaml`/`json` file to avoid long CLI invocations. |
| **Mark as read instead of delete** | Give an option (`--mark-read`) to just mark newsletters as read, keeping them for later reference. |
| **Parallel fetching** | Use `asyncio` or threads to fetch headers faster on very large mailboxes. |
| **GUI / TUI** | Wrap the core logic in a small web UI or a terminal UI (e.g., with `curses`) for interactive selection. |
| **Support other protocols** | Add POP3 or Microsoft Graph API support for Outlook/Exchange mailboxes. |
| **Custom keyword sets** | Allow users to supply their own keyword dictionary via a file or command‑line argument. |
| **Logging** | Add a configurable logging system (file, syslog) to keep an audit trail of deletions. |
| **Scheduled runs** | Provide a systemd timer, cron entry, or Docker container that runs the cleaner automatically. |

Feel free to fork the repository, add any of the above, or adapt the script to your own workflow! Happy cleaning.
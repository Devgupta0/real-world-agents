# Unpaid Bills Email Tracker  

A tiny automation agent that scans an IMAP inbox for bill attachments, stores them locally, and records their due dates in a CSV file.  
It helps you keep track of unpaid monthly bills and avoid late fees.  

---  

## The Problem  

- Monthly bills often arrive as email attachments (PDF, JPG, PNG, …).  
- It's easy to miss a due date, especially when the attachment name or email body contains the date in an unexpected format.  
- Missing a due date can lead to unnecessary late‑fee charges.  

## How It Works  

1. **Connect to your mailbox** using IMAP credentials supplied via environment variables.  
2. **Fetch every message** in the `INBOX`.  
3. For each message that hasn't been recorded yet:  
   * Iterate over its attachments and keep only typical document types (`.pdf`, `.png`, `.jpg`, `.jpeg`).  
   * Try to infer the bill’s due date:  
     * First, look for a date pattern inside the attachment filename (`YYYY‑MM‑DD` or `YYYY/MM/DD`).  
     * If the filename yields nothing, search the email body for a “Due Date” pattern (`MM/DD/YYYY`, `MM-DD-YY`, etc.).  
   * Save the attachment to a local folder (default `./bills`).  
   * Append a row to a CSV file (default `bills.csv`) containing:  

| UID | Received | Filename | Due Date | Saved Path |
|-----|----------|----------|----------|------------|

4. **Optional listing** – with `--list-upcoming N` the script prints all unpaid bills whose due date falls within the next *N* days (default 7).  

The script can be run in **dry‑run** mode to see what would happen without writing any files.  

---  

## Usage  

```bash
# Basic run – scan the mailbox and store new attachments
python unpaid_bills_email_tracker.py
```

### Common options  

| Flag | Description |
|------|-------------|
| `--folder PATH` | Directory where attachments are saved (default `./bills`). |
| `--csv FILE` | CSV file used for tracking (default `bills.csv`). |
| `--dry-run` | Show actions without creating files or modifying the CSV. |
| `--list-upcoming [DAYS]` | After scanning, list bills due within the next *DAYS* days (default 7). |

### Example commands  

```bash
# Store attachments in a custom folder and use a custom CSV file
python unpaid_bills_email_tracker.py --folder /home/user/Documents/Bills --csv my_bills.csv
```

```bash
# Perform a dry run to verify what would be downloaded
python unpaid_bills_email_tracker.py --dry-run
```

```bash
# Scan mailbox and then list bills due in the next 3 days
python unpaid_bills_email_tracker.py --list-upcoming 3
```

```bash
# Combine all options
python unpaid_bills_email_tracker.py \
    --folder ~/Bills \
    --csv ~/Bills/tracking.csv \
    --list-upcoming 10
```

---  

## Requirements  

| Requirement | How to install |
|-------------|----------------|
| **Python 3.8+** | Already bundled on most systems; otherwise install from <https://www.python.org/downloads/> |
| **IMAP access** | Enable IMAP in your email provider (e.g., Gmail → Settings → Forwarding & POP/IMAP). |
| **App‑specific password** (if 2FA is enabled) | Generate one in your provider’s security settings. |
| **Standard library only** | No external packages are required; the script uses `imaplib`, `email`, `pathlib`, etc. |

Set the required environment variables before running the script:

```bash
export IMAP_HOST=imap.gmail.com
export IMAP_USER=your.email@example.com
export IMAP_PASS=your_app_specific_password
```

---  

## Ideas to Extend  

1. **Label or move processed emails** – after a successful download, add a label (Gmail) or move the message to a “Processed” folder to keep the inbox tidy.  
2. **Support multiple mailboxes** – accept a config file with several accounts and run them in parallel.  
3. **Better date extraction** – integrate OCR (e.g., `pytesseract`) to read dates from scanned PDF images.  
4. **Reminder notifications** – send a daily summary via email, Slack, or push notification when a due date is approaching.  
5. **Web UI / Dashboard** – visualise upcoming bills, filter by vendor, and manually edit due dates.  
6. **Automatic payment triggers** – hook into payment APIs (Plaid, Stripe, bank‑specific APIs) to schedule payments automatically.  
7. **Docker container** – package the script with a cron entry for hands‑off, always‑on monitoring.  

Feel free to fork, tweak, and share your improvements!
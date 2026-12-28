# Utility Bill Due Date Tracker  

A tiny command‑line tool that watches a folder (or an IMAP inbox) for new PDF utility bills, extracts the payment due date, and records the information in a CSV log. No external libraries required – just pure Python 3.

---  

## The Problem  

Every month utility providers (electric, water, internet, etc.) email or upload PDF invoices.  
- PDFs land in a generic “Bills” folder or your email inbox.  
- Due dates are buried in the document text.  
- Missing a due date means late fees, service interruptions, and unnecessary stress.

**Utility Bill Due Date Tracker** automates the tedious part: find the PDFs, pull out the due date, and keep a persistent, searchable record.

---  

## How It Works  

1. **Source selection** – Either a local directory (`--folder`) or an IMAP mailbox (`--imap`).  
2. **PDF discovery** –  
   * Local mode: scans the folder for `*.pdf`.  
   * IMAP mode: connects via SSL, selects a mailbox, fetches *unseen* PDF attachments, and saves them locally.  
3. **Text extraction** – Reads the PDF binary and decodes it as UTF‑8 (ignoring errors). This works for most text‑based PDFs without pulling in heavy PDF libraries.  
4. **Due‑date detection** – A simple regular expression looks for patterns such as:  

   * `Due Date: 04/15/2024`  
   * `Pay by 2024-04-15`  

   The match is normalised to ISO format (`YYYY‑MM‑DD`).  
5. **Logging** – Each discovered bill is appended to a CSV file with three columns:  

   | filename | due_date | added_at (UTC) |
   |----------|----------|----------------|

   The CSV is created automatically if it does not exist.  
6. **Dry‑run mode** – `--dry-run` shows what would happen without touching the filesystem or CSV.

---  

## Usage  

```bash
# Scan a local folder and write results to bills.csv
python3 bill_tracker.py --folder ./bills --csv ./bills.csv

# Same as above, but only preview the actions
python3 bill_tracker.py --folder ./bills --csv ./bills.csv --dry-run

# Pull unseen PDF attachments from an IMAP inbox, store them locally,
# and log them (real run)
python3 bill_tracker.py --imap --csv ./bills.csv

# IMAP dry‑run (shows which PDFs would be downloaded and processed)
python3 bill_tracker.py --imap --csv ./bills.csv --dry-run
```

### Command‑line flags (shown by `-h`)

| Flag | Description |
|------|-------------|
| `--folder PATH` | Path to a local directory containing PDF bills. |
| `--imap` | Enable IMAP mode (requires environment variables). |
| `--csv PATH` | Destination CSV log file (will be created if missing). |
| `--dry-run` | Show actions without writing files or updating the CSV. |
| `--imap-folder NAME` | Remote mailbox to search (default: `INBOX`). |
| `--imap-server HOST` | Override the `IMAP_SERVER` environment variable. |
| `--email-user USER` | Override the `EMAIL_USER` environment variable. |
| `--email-pass PASS` | Override the `EMAIL_PASS` environment variable. |

### Required environment variables for IMAP mode  

| Variable | Meaning |
|----------|---------|
| `EMAIL_USER` | IMAP username (usually your email address). |
| `EMAIL_PASS` | Password or app‑specific token. |
| `IMAP_SERVER` | Hostname, e.g., `imap.gmail.com`. |
| `IMAP_FOLDER` *(optional)* | Remote mailbox, defaults to `INBOX`. |

You can also pass the same values via the corresponding command‑line flags to avoid exporting them.

---  

## Requirements  

| Requirement | Details |
|-------------|---------|
| Python | 3.8+ (standard library only). |
| External packages | **None** – the script uses only `argparse`, `csv`, `datetime`, `email`, `imaplib`, `logging`, `os`, `re`, `sys`, `pathlib`, and `typing`. |
| OS | Any OS that can run Python (Linux, macOS, Windows). |
| PDF format | Text‑based PDFs (the naive UTF‑8 decode works). For scanned/image PDFs you’ll need OCR – not covered out of the box. |

---  

## Ideas to Extend  

1. **Robust PDF OCR** – Integrate `pytesseract` or `pdfminer.six` to handle scanned bills.  
2. **Better date parsing** – Use `dateutil.parser` (optional dependency) for ambiguous formats.  
3. **Notification system** – Add email, SMS, or desktop alerts when a due date is within 3 days.  
4. **Recurring bills** – Detect and auto‑populate future due dates for monthly subscriptions.  
5. **Web UI / Dashboard** – Serve the CSV as a simple Flask app with calendar view.  
6. **Duplicate detection** – Skip logging if the same filename + due date already exists.  
7. **Config file** –
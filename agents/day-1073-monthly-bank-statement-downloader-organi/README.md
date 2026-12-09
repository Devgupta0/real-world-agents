# Monthly Bank Statement Downloader & Organizer  

A single‑file Python script that automatically fetches the latest bank statement PDF (from Gmail or directly from a bank’s web portal), renames it to a tidy `YYYY‑MM‑<BankName>.pdf`, and stores it in a folder of your choice.

---  

## The problem  

- Every month banks send PDF statements either as email attachments or through an online portal.  
- These PDFs end up scattered across the inbox, the downloads folder, or a vague “Bank Statements” directory.  
- Manually locating, renaming, and moving them is tedious, error‑prone, and makes it hard to keep personal finance records or prepare taxes.  

## How it works  

1. **Choose a source** – either  
   * `gmail` – connect to a Gmail mailbox via IMAP and look for the newest email that contains a PDF attachment, or  
   * `bank` – log in to a bank’s web portal using `requests` and download the most recent statement PDF.  

2. **Identify the statement** –  
   * For Gmail, the script searches the inbox for messages with PDF attachments (optionally limited by a `--since` date) and picks the newest one.  
   * For the web portal, the implementation (left as a placeholder) would request the statement list and download the latest file.  

3. **Derive a filename** – the email’s `Date` header (or the statement’s timestamp) provides the `YYYY‑MM` prefix, and the sender’s domain (or a supplied `BANK_NAME`) supplies the `<BankName>` part.  

4. **Save the file** – the PDF is written to the user‑specified `--output-dir`. A `--dry-run` flag lets you preview the action without creating any files.  

All credentials are read from environment variables, so nothing sensitive lives in the script itself.  

---  

## Usage  

```bash
# 1️⃣ Download the newest statement from Gmail (needs GMAIL_USER & GMAIL_APP_PASSWORD)
python downloader.py --source gmail --output-dir ~/Statements

# 2️⃣ Download from a bank portal (needs BANK_URL, BANK_USER, BANK_PASS, BANK_NAME)
python downloader.py --source bank --output-dir ~/Statements

# 3️⃣ Preview what would happen without writing files
python downloader.py --source gmail --dry-run

# 4️⃣ Only consider statements received on/after a specific date
python downloader.py --source gmail --since 2024-01-01 --output-dir ~/Statements
```

**Environment variables**

| Variable | Meaning |
|----------|---------|
| `GMAIL_USER` | Gmail address (e.g., `my.email@gmail.com`) |
| `GMAIL_APP_PASSWORD` | App‑specific password for IMAP access |
| `BANK_URL` | Base URL of the bank’s online portal |
| `BANK_USER` | Username for the bank portal |
| `BANK_PASS` | Password for the bank portal |
| `BANK_NAME` | Human‑readable bank name (used in the filename) |

---  

## Requirements  

- **Python** 3.8+ (standard library only, except for the optional `requests` dependency)  
- `requests` **only** when `--source bank` is used: `pip install requests`  
- Internet access (IMAP for Gmail, HTTPS for the bank portal)  

No external configuration files are needed; the script is completely self‑contained.  

---  

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Multiple accounts** | Accept a config file (YAML/JSON) listing several Gmail accounts or bank credentials and download each statement in one run. |
| **Better bank‑portal support** | Implement Selenium or Playwright fallback for banks that rely on JavaScript/2‑FA. |
| **Metadata logging** | Write a CSV/JSON log (`date,bank,filename,source`) to enable quick reporting or integration with budgeting tools. |
| **Cloud storage sync** | Add an optional flag to automatically upload the saved PDF to Google Drive, Dropbox, or an S3 bucket. |
| **Notification** | Send a desktop or email notification when a new statement has been saved (e.g., via `notify-send` or SMTP). |
| **Duplicate detection** | Compare checksums of existing files to avoid re‑downloading the same statement. |
| **Docker container** | Package the script with all dependencies into a tiny Docker image for scheduled cron execution. |
| **Security hardening** | Use OS keyrings (e.g., `keyring` library) instead of plain environment variables for storing passwords. |

Feel free to fork, improve, and share your enhancements! Happy budgeting.
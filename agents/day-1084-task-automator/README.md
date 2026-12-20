# Task Automator

A tiny command‑line utility that downloads a (JSON/CSV) report from a web service that requires an API key and stores it locally with a date‑stamped filename.

---

## The problem

Many workplaces expose daily or weekly reports through a simple HTTP endpoint that must be fetched with an API key.  
People often:

* Open a browser, log in, click “Download”, rename the file, move it to a folder.  
* Run a manual `curl` command and then copy‑paste the output somewhere.  

Doing this manually each day wastes time, introduces inconsistencies, and makes it easy to forget to run the download altogether.

---

## How it works

`task_automator.py` is a self‑contained Python script that:

1. **Reads the API key** from the environment variable `TASK_AUTOMATOR_API_KEY`.  
2. **Builds the request** with an `Authorization: Bearer <key>` header.  
3. **Downloads the file** using `requests` if it is installed, otherwise falls back to the standard‑library `urllib`.  
4. **Creates the output directory** (if needed).  
5. **Writes the data** to a file named  

   ```
   <filename‑prefix>_YYYY-MM-DD.<ext>
   ```

   where `<ext>` is taken from the URL (default `.dat`).  
6. **Prints a human‑readable summary** (size and path).  
7. Optional `--dry-run` mode shows what would happen without performing network or filesystem actions.  
8. If `TASK_AUTOMATOR_DEBUG` is set, full tracebacks are shown on error.

All of this is done with the Python standard library (plus optional `requests`) and a few lines of code.

---

## Usage

```bash
# 1️⃣ Export your API key (once per session or add to your shell profile)
export TASK_AUTOMATOR_API_KEY=your_api_key_here

# 2️⃣ Run the script – minimal required arguments
python task_automator.py \
    --url https://example.com/reports/daily_report.csv \
    --output-dir ./reports
```

Typical output:

```
Downloaded 2.3 MiB to /full/path/to/reports/report_2023-11-27.csv
```

### Full set of flags

| Flag | Description | Example |
|------|-------------|---------|
| `--url` *(required)* | Full URL of the report to download. | `--url https://api.example.com/report.json` |
| `--output-dir` | Directory where the file will be saved (defaults to `.`). | `--output-dir ~/my_reports` |
| `--dry-run` | Show actions without performing network request or file write. | `--dry-run` |
| `--filename-prefix` | Prefix for the saved file name (default: `report`). | `--filename-prefix sales` |
| `-h, --help` | Show usage help. | `-h` |

#### Dry‑run example

```bash
python task_automator.py \
    --url https://example.com/report.csv \
    --output-dir ./reports \
    --dry-run
```

Output:

```
[DRY RUN] Would download: https://example.com/report.csv
[DRY RUN] Using API key from environment (not shown).
[DRY RUN] Would write to: /full/path/to/reports/report_2023-11-27.csv
```

---

## Requirements

| Requirement | Details |
|-------------|---------|
| Python | `>=3.7` (uses `pathlib`, f‑strings, `datetime.date`). |
| `requests` (optional) | If installed, the script prefers it for a cleaner API and better timeout handling. If missing, it automatically falls back to `urllib`. |
| Environment variable | `TASK_AUTOMATOR_API_KEY` must be set to a valid API token before execution. |
| (Optional) Debug mode | Set `TASK_AUTOMATOR_DEBUG=1` to get full tracebacks on failures. |

No external configuration files are needed.

---

## Ideas to extend

* **Multiple URLs** – accept a file with a list of report URLs and loop over them.  
* **Authentication methods** – support API keys via query parameters, Basic Auth, or OAuth2 client‑credentials flow.  
* **Schedule with cron / systemd** – ship a small wrapper that installs a cron job for daily execution.  
* **Automatic post‑processing** – pipe the downloaded CSV/JSON into a transformation script (e.g., Pandas aggregation) before saving.  
* **Logging** – add structured JSON logging to a file for audit trails.  
* **Checksum verification** – optionally verify a server‑provided SHA256 hash to ensure integrity.  
* **Parallel downloads** – use `concurrent.futures` to fetch several reports concurrently.  

Feel free to fork, tweak, and integrate the script into your own automation pipelines!
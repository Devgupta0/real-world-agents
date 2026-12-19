# Task Automator

## The problem

Every day we download a handful of files into a folder (e.g., a *Downloads* directory).  
Manually sorting them into sub‑folders by type, and occasionally cleaning out old files, wastes precious time and creates clutter.

## How it works

`task_automator.py` is a tiny, self‑contained Python script that:

* Scans a **source** folder (non‑recursively).  
* Moves each file into a sub‑folder named after its lower‑cased extension (`.pdf → pdf/`, `.jpg → jpg/`, etc.).  
* Optionally deletes files older than a user‑specified number of days.  
* Offers a **dry‑run** mode so you can preview actions before any changes are made.  
* Logs what it does (INFO by default, DEBUG with `--verbose`).  
* Sends a simple JSON notification to a webhook URL if the environment variable `WEBHOOK_URL` is set and the optional `requests` library is available.

The script never hard‑codes secrets; everything is supplied via CLI arguments or environment variables.

## Usage

```bash
# Basic usage – organise files in place
python task_automator.py --source /path/to/downloads

# Specify a different target folder
python task_automator.py --source /path/to/downloads --target /path/to/organized

# Delete files older than 30 days while organising
python task_automator.py --source /path/to/downloads --days 30

# Dry‑run only – see what would happen without moving or deleting anything
python task_automator.py --source /path/to/downloads --dry-run

# Increase verbosity for debugging
python task_automator.py --source /path/to/downloads --verbose

# Combine options
python task_automator.py \
    --source /path/to/downloads \
    --target /path/to/organized \
    --days 14 \
    --dry-run \
    --verbose
```

Run the built‑in help for a full list of arguments:

```bash
python task_automator.py -h
```

## Requirements

| Requirement | Details |
|-------------|---------|
| **Python** | 3.7+ (tested with 3.8‑3.12) |
| **Standard library** | `argparse`, `datetime`, `json`, `logging`, `os`, `sys`, `shutil`, `pathlib` |
| **Optional** | `requests` – needed only if you want webhook notifications (`pip install requests`) |
| **Environment** | `WEBHOOK_URL` (optional) – URL of a JSON‑accepting webhook (e.g., Slack, Discord) |

## Ideas to extend

* **Recursive traversal** – walk sub‑directories and organise files depth‑first.  
* **Custom mapping** – allow a user‑provided JSON/YAML file that maps extensions to arbitrary folder names (e.g., `"docx": "documents"`).  
* **Exclusion patterns** – add `--exclude` flag to skip files matching glob patterns.  
* **Parallel processing** – use `concurrent.futures` to speed up large folders.  
* **GUI front‑end** – wrap the script in a minimal Tkinter or Electron UI for non‑technical users.  
* **Archive mode** – instead of moving files, compress each extension folder into a zip/tar after organising.  
* **Cross‑platform notifications** – integrate with `notify-send` (Linux), `osascript` (macOS), or `win10toast` (Windows) for local desktop alerts.
# Task Automator

## The problem
Every day many users waste valuable time manually deleting or archiving files that are older than a certain age.  
Doing this by hand is error‑prone, repetitive, and often forgotten, leading to cluttered disks and wasted storage.

## How it works
`task_automator.py` scans a target directory (recursively) and checks each file’s modification time.  
If the file is older than the user‑specified number of days, the script either:

* **Deletes** the file (default), or  
* **Moves** it to a “recycle” directory (`--recycle`) for later review.

A `--dry-run` flag lets you preview actions without touching the filesystem.  
All operations are logged to **stderr** with INFO/ERROR levels.

## Usage
```bash
# Delete files older than 30 days in /var/logs
python task_automator.py --path /var/logs --days 30

# Move old files to a trash folder instead of deleting them
python task_automator.py --path /var/logs --days 30 --recycle /tmp/trash

# Preview what would happen (no changes made)
python task_automator.py --path /var/logs --days 30 --dry-run

# Combine recycle and dry‑run
python task_automator.py --path /var/logs --days 90 --recycle /tmp/trash --dry-run
```

### Help
```bash
python task_automator.py -h
```
```
usage: task_automator.py [-h] --path PATH --days DAYS [--recycle RECYCLE] [--dry-run]

Delete or recycle files older than a given age.

optional arguments:
  -h, --help            show this help message and exit
  --path PATH           Directory to scan for old files.
  --days DAYS           Age threshold in days; files older than this will be processed.
  --recycle RECYCLE     If set, old files are moved to this directory instead of being deleted.
  --dry-run             Show actions without modifying the filesystem.
```

## Requirements
| Requirement | Version / Note |
|-------------|----------------|
| Python | >= 3.8 |
| Standard library modules only | `argparse`, `os`, `sys`, `time`, `shutil`, `logging`, `datetime` |
| Optional environment variable | `LOGGING_TOKEN` – ignored unless you add remote logging integration |

Install Python (if not already present) and you’re ready to go—no external dependencies.

## Ideas to extend
- **Config file support** (`yaml`/`json`) for reusable settings.
- **Remote logging** (e.g., send JSON logs to Elasticsearch or a cloud logging service) using `LOGGING_TOKEN`.
- **Parallel processing** with `concurrent.futures` for very large directories.
- **File type filtering** (`--include *.log --exclude *.tmp`).
- **Dry‑run report** saved to a file (`--report /path/to/report.txt`).
- **Scheduling** integration (cron, Windows Task Scheduler) with a wrapper script.
- **GUI** front‑end (Tkinter or web‑based) for non‑technical users.
- **Safety net**: move deleted files to a hidden “.trash” folder before permanent removal, with an automatic purge after N days.
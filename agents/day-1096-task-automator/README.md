# Task Automator  

**Automate the tedious job of cleaning up old files** – move anything older than a configurable number of days from a source folder into an archive folder with a single command.

---

## The problem  

Every day a handful of folders fill up with logs, downloads, temporary documents, or other files that are only needed for a short period.  
Manually sorting and deleting or moving these files wastes time, creates clutter, and can even cause accidental data loss when the wrong files are removed.

---

## How it works  

`task_automator.py` is a tiny, self‑contained Python script that:

1. **Validates** the source and archive directories (creates the archive folder if it doesn’t exist).  
2. **Computes** a cutoff date based on `--days` (default = 30 days).  
3. **Scans** the source directory for regular files whose *modification time* is older than the cutoff.  
4. **Moves** each matching file into the archive folder, preserving its filename.  
5. Supports a **dry‑run** mode that only lists the actions without touching the filesystem.

The script uses only the Python standard library (`argparse`, `os`, `shutil`, `datetime`, etc.), so it works out‑of‑the‑box on any recent Python 3 installation.

---

## Usage  

```bash
# Basic usage – move files older than 30 days
python task_automator.py /path/to/source /path/to/archive

# Specify a different age threshold (e.g., 90 days)
python task_automator.py /path/to/source /path/to/archive --days 90

# Dry‑run to see what would be moved (no changes made)
python task_automator.py /path/to/source /path/to/archive --dry-run

# Combine both options
python task_automator.py /path/to/source /path/to/archive --days 7 --dry-run
```

**Positional arguments**

| Argument | Description |
|----------|-------------|
| `source_dir` | Directory containing the files you want to inspect. |
| `archive_dir` | Destination directory where old files will be moved (created automatically if missing). |

**Optional arguments**

| Flag | Description |
|------|-------------|
| `--days DAYS` | Minimum age (in days) for a file to be considered “old”. Default is `30`. |
| `--dry-run` | List the files that would be moved without performing any moves. |
| `-h, --help` | Show the help message and exit. |

---

## Requirements  

| Requirement | Version / Details |
|-------------|-------------------|
| Python | 3.6+ (uses only the standard library) |
| OS | Any OS with Python installed (Linux, macOS, Windows) |
| Permissions | Read permission on `source_dir` and write permission on `archive_dir` |

Install Python (if not already present) and you’re ready to go – no external packages needed.

---

## Ideas to extend  

| Feature | Description |
|---------|-------------|
| **Recursive scanning** | Add a `--recursive` flag to walk sub‑directories while preserving relative paths in the archive. |
| **File type filter** | Allow inclusion/exclusion patterns (`--include *.log` or `--exclude *.tmp`). |
| **Logging** | Write actions to a log file (`--log /path/to/log.txt`) for audit trails. |
| **Parallel processing** | Use `concurrent.futures` to move files concurrently on large datasets. |
| **Config file** | Support a YAML/JSON config for reusable settings (source, archive, days, etc.). |
| **Integration with cron / task scheduler** | Provide a sample systemd timer or crontab entry to run the script automatically. |
| **Dry‑run report** | Output a CSV/JSON summary of files that would be moved (size, age, path). |
| **Safety net** | Move files to a temporary “trash” folder first, with an optional `--purge` to delete them permanently after a grace period. |

Feel free to fork the repository and add any of the above features—or invent your own! Happy automating.
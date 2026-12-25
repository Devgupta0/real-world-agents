# Task Automator  

## The problem  
Every day many users have to clean up old files (logs, downloads, backups, etc.) by hand.  
Scanning a folder, checking each file’s modification date, and moving the ones that are
older than a certain threshold is repetitive, error‑prone, and wastes valuable time.

## How it works  
`task_automator.py` is a tiny, self‑contained Python script that:

1. **Scans** a source directory for regular files.  
2. **Compares** each file’s last‑modification timestamp with a cutoff date (`now – N days`).  
3. **Moves** files older than the cutoff into an archive directory (created automatically if needed).  
4. Offers a **dry‑run** mode to preview actions and a **verbose** flag for detailed logging.  

The script uses only the Python standard library (`argparse`, `pathlib`, `shutil`, `datetime`,
etc.), so no external dependencies are required.

## Usage  

```bash
# Basic usage – move files older than 30 days (default)
python task_automator.py /path/to/source /path/to/archive

# Specify a custom age threshold (e.g., 90 days)
python task_automator.py /path/to/source /path/to/archive -d 90

# Dry‑run to see what would be moved without touching any files
python task_automator.py /path/to/source /path/to/archive --dry-run

# Verbose output (shows each file processed and the final summary)
python task_automator.py /path/to/source /path/to/archive -v

# Combine options: dry‑run with a 60‑day threshold and verbose logging
python task_automator.py /path/to/source /path/to/archive -d 60 --dry-run -v
```

**Positional arguments**

| Argument      | Description                                          |
|---------------|------------------------------------------------------|
| `source_dir`  | Directory containing the files to examine.           |
| `archive_dir` | Destination directory where old files will be stored.|

**Optional flags**

| Flag                | Description                                                            |
|---------------------|------------------------------------------------------------------------|
| `-h, --help`        | Show help message and exit.                                            |
| `-d DAYS, --days DAYS` | Age threshold in days (default: `30`).                                 |
| `--dry-run`         | Show actions without moving any files.                                 |
| `-v, --verbose`     | Print detailed processing information.                                 |

## Requirements  

| Requirement | Version / Notes |
|-------------|-----------------|
| Python      | ≥ 3.8 (uses `pathlib` and f‑strings) |
| OS          | Any OS with a POSIX‑compatible filesystem (Windows, macOS, Linux) |

No third‑party packages or external configuration files are needed.

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive scanning** | Walk sub‑directories (`Path.rglob("*")`) to archive old files nested deeper in the tree. |
| **Config file** | Allow a YAML/JSON file to store default source/archive paths, age thresholds, and flags. |
| **Logging to file** | Add a `--log FILE` option that writes the verbose output to a log file for audit trails. |
| **Parallel processing** | Use `concurrent.futures.ThreadPoolExecutor` to speed up scanning on very large directories. |
| **Custom actions** | Instead of moving, offer `--copy`, `--compress`, or `--delete` actions for different retention policies. |
| **Dry‑run report** | Output a summary CSV/JSON of files that would be moved, useful for integration with other tools. |
| **Integration with cloud storage** | Extend the script to move files to an S3 bucket or Google Drive folder via their SDKs. |
| **Scheduling** | Provide a small wrapper (systemd service, cron job, Windows Task Scheduler) to run the script automatically. |
| **Safety checks** | Add a confirmation prompt before moving more than a configurable number of files. |
| **Unit tests** | Include a pytest suite covering edge cases (permission errors, empty directories, etc.). |
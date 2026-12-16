# Task Automator

## The problem
Every day many of us have to clean up old files (log files, temporary data, cache, etc.) that are no longer needed. Doing this manually is tedious, error‑prone, and wastes valuable time that could be spent on more important work.

## How it works
`Task Automator` is a tiny Python script that:

1. **Scans** a user‑specified directory (recursively) for regular files.  
2. **Compares** each file’s modification timestamp with the age threshold supplied via `--days`.  
3. **Deletes** files older than the threshold, or merely lists them when run in *dry‑run* mode.  

The script handles missing directories, permission errors, and negative age inputs gracefully, printing helpful messages to `stderr` when something goes wrong. No secrets or external services are required.

## Usage
```bash
# Basic usage – delete files older than 30 days in /tmp/logs
python task_automator.py --path /tmp/logs --days 30

# Dry‑run – see what would be deleted without actually removing anything
python task_automator.py --path /tmp/logs --days 30 --dry-run

# Using a home‑directory shortcut
python task_automator.py --path ~/Downloads --days 7

# Show the help message
python task_automator.py -h
```

### Command‑line options
| Option | Description |
|--------|-------------|
| `--path` | **Required.** Directory to scan. Accepts `~` and relative paths. |
| `--days` | **Required.** Delete files older than this many days (integer ≥ 0). |
| `--dry-run` | Optional. List files that would be removed without deleting them. |
| `-h, --help` | Show the help/usage information. |

## Requirements
- **Python 3.7+** (the script uses `pathlib` and type hints available in recent versions).  
- No third‑party libraries are needed; everything relies on the Python standard library.  

To verify your Python version:
```bash
python --version   # should report 3.7 or newer
```

## Ideas to extend
- **Config file support** – read default `--path` and `--days` values from a YAML/JSON file.  
- **Logging** – replace `print` statements with the `logging` module for configurable verbosity and log files.  
- **Safety net** – move deleted files to a temporary “trash” directory instead of permanent removal, allowing recovery.  
- **Parallel scanning** – use `concurrent.futures` to speed up directory walks on very large trees.  
- **Cross‑platform UI** – wrap the script in a simple GUI (e.g., with `tkinter` or `PySimpleGUI`) for users who prefer point‑and‑click.  
- **Integration with cron** – provide a sample crontab entry to run the cleanup automatically at regular intervals.  

Feel free to fork the repository, add features, and share your improvements with the community!
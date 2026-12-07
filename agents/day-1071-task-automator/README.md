# Task Automator

A tiny Python utility that automatically removes (or lists) files older than a given number of days in a specified directory. Perfect for cleaning up log files, temporary data, or any stale files that accumulate over time.

---

## The problem

Many everyday workflows generate files that are only useful for a limited period (e.g., log rotation, cache files, temporary uploads).  
Manually locating and deleting those old files is tedious, error‑prone, and wastes valuable time.

---

## How it works

1. **Parse arguments** – `--path`, `--days`, optional `--recursive` and `--dry‑run` flags.  
2. **Collect candidate files** – either a flat list (`Path.iterdir()`) or a recursive walk (`Path.rglob("*")`).  
3. **Filter by age** – compare each file’s modification timestamp with a cutoff date (`now - days`).  
4. **Delete or list** – if `--dry‑run` is set, the script only logs what would be removed; otherwise it attempts to delete each file, handling permission errors and other OS issues gracefully.  
5. **Report** – final log messages summarise what happened.

All operations are logged to the console with clear INFO/WARNING/ERROR levels.

---

## Usage

```bash
# Basic usage – delete files older than 30 days in /var/log
python task_automator.py --path /var/log --days 30

# Dry‑run first to see what would be removed
python task_automator.py --path /var/log --days 30 --dry-run

# Recursively scan sub‑directories
python task_automator.py --path /var/log --days 30 --recursive

# Combine both flags
python task_automator.py --path /var/log --days 30 --recursive --dry-run
```

**Help output**

```bash
python task_automator.py -h
```

```
usage: task_automator.py [-h] --path PATH --days DAYS [--recursive] [--dry-run]

Delete files older than a given age in a directory.

optional arguments:
  -h, --help       show this help message and exit
  --path PATH      Target directory to scan.
  --days DAYS      Delete files older than this many days.
  --recursive      Recursively scan subdirectories.
  --dry-run        List files that would be deleted without removing them.
```

---

## Requirements

| Requirement | Reason |
|-------------|--------|
| Python 3.8+ | Uses `pathlib`, f‑strings, and type hints (`list[Path]`). |
| Standard library only | No external dependencies; just `argparse`, `logging`, `datetime`, `pathlib`, `os`, `sys`. |
| Execution permission (optional) | `chmod +x task_automator.py` lets you run it as `./task_automator.py`. |

Install Python if it isn’t already available:

```bash
# Debian/Ubuntu
sudo apt-get update && sudo apt-get install python3

# macOS (with Homebrew)
brew install python
```

---

## Ideas to extend

- **Config file support** – read defaults (path, days, recursion) from a YAML/JSON file.
- **Safety net** – move files to a “trash” folder instead of permanently deleting them.
- **File type filters** – only act on specific extensions (`--ext .log .tmp`).
- **Parallel processing** – use `concurrent.futures` for massive directories.
- **Integration with cron** – schedule the script to run nightly (e.g., `0 2 * * * /usr/bin/python3 /path/to/task_automator.py ...`).
- **Reporting** – output a CSV/JSON summary of deleted files for audit trails.
- **Dry‑run preview UI** – generate an HTML page listing candidates with checkboxes for manual approval.

Feel free to fork, tweak, and adapt the script to your own workflow! 🚀
# Task Automator

A tiny command‑line utility that moves files older than a given number of days from a source directory into an archive directory.  
Keep your Downloads, workspace, or any folder tidy without spending a minute manually sorting files.

---

## The problem

Every day we download installers, logs, or temporary data that we never delete.  
A cluttered folder makes it harder to find what you need, and manually moving old files wastes time.

**Task Automator** solves this by:

* Scanning a directory,
* Identifying files older than a configurable age,
* Moving them to an archive folder (creating it if necessary),
* Offering a dry‑run mode to preview actions before anything is changed.

---

## How it works

1. **Parse arguments** – source dir, archive dir, age threshold (`--days`), `--dry-run`, and `--verbose`.
2. **Validate** that the source exists and that the archive can be created (or would be created in dry‑run).
3. Compute the **cut‑off datetime** (`now – N days`).
4. Iterate over each file in the source directory:
   * If the file’s *modification time* is older than the cut‑off, move it (or print a dry‑run line).
   * Otherwise, optionally log that the file is recent.
5. Print a summary of processed and moved files.

All operations are wrapped in small helper functions (`log`, `error`, `is_older_than`, `ensure_directory`, `move_file`) that keep the script readable and easy to extend.

---

## Usage

```bash
# Basic usage – move files older than 30 days (default)
python task_automator.py /path/to/source /path/to/archive
```

```bash
# Specify a custom age threshold (e.g., 7 days)
python task_automator.py /path/to/source /path/to/archive -d 7
```

```bash
# Dry‑run: see what would happen without moving any files
python task_automator.py /path/to/source /path/to/archive --dry-run
```

```bash
# Verbose output: get a line for every file examined
python task_automator.py /path/to/source /path/to/archive -v
```

```bash
# Combine options: dry‑run, verbose, and a 14‑day threshold
python task_automator.py /path/to/source /path/to/archive -d 14 --dry-run -v
```

**Help**

```bash
python task_automator.py -h
```

```
usage: task_automator.py [-h] [-d DAYS] [--dry-run] [-v] source archive

Move files older than N days from source to archive.

positional arguments:
  source                Directory containing files to evaluate
  archive               Directory to receive old files (will be created if missing)

optional arguments:
  -h, --help            show this help message and exit
  -d DAYS, --days DAYS  Consider files older than this many days as candidates (default: 30)
  --dry-run             Print actions without moving any files
  -v, --verbose         Enable verbose output
```

---

## Requirements

| Requirement | Minimum version |
|-------------|-----------------|
| Python      | 3.7+ (uses `pathlib`, `datetime`, f‑strings) |
| Standard library modules only (`argparse`, `os`, `shutil`, `sys`, `time`, `datetime`, `pathlib`) – no external packages needed. |

Make sure the script is executable (or invoke it with `python`). On Unix‑like systems you can also run:

```bash
chmod +x task_automator.py
./task_automator.py /src /archive
```

---

## Ideas to extend

| Idea | Description |
|------|-------------|
| **Recursive mode** | Add a `--recursive` flag to walk sub‑directories and preserve relative paths in the archive. |
| **File type filter** | Allow `--ext .log .tmp` to move only selected extensions. |
| **Logging to a file** | Write actions (or dry‑run output) to a log file for audit trails. |
| **Config file support** | Load defaults (source, archive, days, etc.) from `~/.task_automator.yaml`. |
| **Cross‑platform UI** | Wrap the script with a tiny Tkinter/Qt GUI for users uncomfortable with the terminal. |
| **Scheduled execution** | Provide a systemd timer, launchd plist, or Windows Task Scheduler wrapper to run nightly. |
| **Safety lock** | Prompt before moving if more than a certain number of files would be affected. |
| **Dry‑run report** | Output a CSV/JSON summary of files that would be moved (size, age, path). |

Feel free to fork, tweak, and share your enhancements!
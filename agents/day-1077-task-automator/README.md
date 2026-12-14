# Task Automator – File Organizer

A tiny command‑line utility that scans a directory and moves each file into a sub‑directory named after its file extension (e.g. `report.pdf` → `pdf/report.pdf`).  
It can optionally limit processing to files older than a given number of days and can perform a dry run to show what would happen without touching the filesystem.

---

## The Problem

Every day we accumulate a handful of loose files (downloads, receipts, logs, etc.) that end up scattered across a single folder.  
Manually sorting them into extension‑based sub‑folders is tedious, error‑prone, and wastes valuable time.

---

## How It Works

1. **Traverse the target directory** – only the top‑level entries are inspected; existing sub‑folders are ignored.  
2. **Filter by age (optional)** – if `--days N` is supplied, only files whose *modification time* is older than `N` days are processed.  
3. **Determine the destination folder** – the file’s extension (lower‑cased, without the dot) becomes the folder name. Files without an extension go to `no_extension`.  
4. **Create the destination folder** – created under the source directory, or under the directory pointed to by the `ARCHIVE_ROOT` environment variable.  
5. **Move the file** – if a file with the same name already exists, a timestamp suffix is added to avoid overwriting.  
6. **Dry‑run mode** – with `--dry-run` the script only prints the actions it *would* take.

All logic is implemented with the Python standard library, so no extra dependencies are required.

---

## Usage

```bash
# Basic usage – organize everything in place
python task_automator.py /path/to/target

# Only move files older than 30 days
python task_automator.py /path/to/target --days 30

# Show what would happen without moving anything
python task_automator.py /path/to/target --dry-run

# Combine both options
python task_automator.py /path/to/target --days 90 --dry-run
```

### Using an archive root

Set the `ARCHIVE_ROOT` environment variable to relocate the organized folders elsewhere:

```bash
export ARCHIVE_ROOT=/path/to/archive
python task_automator.py /path/to/target
```

In this mode the files are moved into `<ARCHIVE_ROOT>/<extension>/` while the original directory remains untouched (except for the files that get moved).

---

## Requirements

| Item | Minimum version |
|------|-----------------|
| Python | 3.8+ (uses `pathlib` and `typing` features) |
| OS | Any OS with a POSIX‑compatible or Windows filesystem (the script works on both) |
| External libraries | **None** – only the Python standard library is used |

---

## Ideas to Extend

| Feature | Description |
|---------|-------------|
| **Recursive scanning** | Walk sub‑directories recursively and preserve the original relative path inside the archive. |
| **Custom folder naming** | Allow a `--pattern` argument (e.g., `year-month`) to group files by date instead of extension. |
| **Conflict resolution strategies** | Provide options such as `--overwrite`, `--skip`, or `--rename-with-hash` for name collisions. |
| **Logging** | Write a detailed log file (JSON or CSV) of every move for audit trails. |
| **Parallel processing** | Use `concurrent.futures.ThreadPoolExecutor` to speed up large directories. |
| **GUI front‑end** | Wrap the script in a tiny Tkinter or PySimpleGUI app for users who prefer a graphical interface. |
| **Integration with cloud storage** | Add optional support for moving files to an S3 bucket or Google Drive folder. |
| **Configuration file** | Read defaults (e.g., `days`, `dry_run`, `archive_root`) from a `~/.task_automator.yaml`. |
| **Safety net** | Implement a “undo” feature that records the original locations and can restore files on demand. |

Feel free to fork the repository, add any of the above features, or tailor the script to your own workflow!
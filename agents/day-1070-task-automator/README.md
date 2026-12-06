# Task Automator

## The problem  
Every day many of us dump files—images, documents, archives, audio, video—into a single folder (often `~/Downloads`).  
Manually sorting them into appropriate sub‑folders is tedious, error‑prone, and wastes precious time.

## How it works  
`task_automator.py` scans a source directory, classifies each file by its extension using a built‑in map, and moves the file into a corresponding sub‑folder (`Images`, `Documents`, `Archives`, `Audio`, `Video`, or `Others`).  

* **Classification** – `classify_file()` looks up the lower‑cased suffix in `EXTENSION_MAP`. Unknown extensions fall back to `Others`.  
* **Moving** – `move_file()` creates the destination folder (if needed) and moves the file with `shutil.move()`. A *dry‑run* mode prints the intended actions without touching the filesystem.  
* **Cleaning up** – With `--remove-empty`, empty folders left behind in the source tree are recursively deleted (also supports dry‑run).  
* **Error handling** – All filesystem operations are wrapped in `try/except` blocks; failures are reported to `stderr` but do not abort the whole run.

The script relies only on the Python standard library, making it portable and easy to integrate into any workflow.

## Usage  

```bash
# Basic run – organize ~/Downloads in‑place
python task_automator.py

# Specify a custom source directory
python task_automator.py --source /path/to/unsorted

# Send organized files to a different destination tree
python task_automator.py --source /path/to/unsorted --dest /path/to/organized

# Dry‑run only – see what would happen without moving anything
python task_automator.py --dry-run

# Dry‑run with cleanup – preview removal of empty folders
python task_automator.py --dry-run --remove-empty

# Full execution: organize and then delete empty folders left behind
python task_automator.py --remove-empty
```

**Help output**

```bash
python task_automator.py -h
```

```
usage: task_automator.py [-h] [--source DIR] [--dest DIR] [--dry-run] [--remove-empty]

Organize files in a folder by moving them into type‑based subfolders.

optional arguments:
  -h, --help           show this help message and exit
  --source DIR         Directory containing the files to organize (default: ~/Downloads).
  --dest DIR           Base directory where organized subfolders will be created (default: same as source).
  --dry-run            Show what would be done without moving any files.
  --remove-empty       Delete empty subfolders in the source after moving.
```

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.8+ | Uses `pathlib`, type hints, and f‑strings. |
| No external packages | The script only imports modules from the Python standard library (`argparse`, `os`, `shutil`, `sys`, `pathlib`, `typing`). |

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Custom extension mapping** | Accept a JSON/YAML file via `--config` to let users define their own extension → folder mappings. |
| **Recursive scanning** | Add a flag (`--recursive`) to walk sub‑directories of the source and organize files found at any depth. |
| **Conflict resolution** | Detect name clashes and offer strategies (`--rename`, `--overwrite`, `--skip`). |
| **Logging** | Write a detailed log file (`--log FILE`) with timestamps, actions, and any errors. |
| **GUI wrapper** | Provide a tiny Tkinter or Electron front‑end for users uncomfortable with the CLI. |
| **Cross‑platform shortcuts** | Bundle as a small executable (e.g., via PyInstaller) and register a right‑click “Organize here” action in the OS file explorer. |
| **File preview** | Before moving, optionally open a thumbnail or quick‑look preview for image/video files. |
| **Integration with cloud storage** | Add support for moving files into cloud‑mounted folders (e.g., Google Drive, OneDrive). |

Feel free to fork, tweak the mapping, or add any of the extensions above to better fit your workflow!
# Task Automator

## The problem  

Every day we download a handful of files – PDFs, images, spreadsheets, archives – and then spend valuable minutes (or even hours) manually sorting them into the right folders. The repetitive nature of this task wastes time and makes the download folder quickly become a chaotic mess.

## How it works  

`task_automator.py` is a tiny, self‑contained Python script that:

1. **Scans a source directory** (by default `~/Downloads`).  
2. **Looks at each file’s extension** and decides which sub‑folder it belongs to, using a built‑in mapping (e.g. `pdf → Documents`, `jpg → Images`).  
3. **Creates the destination sub‑folder if needed** and moves the file there.  
4. **Handles errors gracefully** – permission problems or name clashes are reported but don’t stop the whole run.  
5. **Supports a dry‑run mode** so you can preview actions before anything is changed.  
6. **Allows custom mappings** via the environment variable `TASK_AUTOMATOR_MAPPING` (JSON format).

The script only touches files in the top level of the source directory; existing sub‑folders are left untouched.

## Usage  

```bash
# Basic run – organize the default ~/Downloads folder in place
python task_automator.py

# Specify a different source directory
python task_automator.py --source /path/to/Inbox

# Move files to a separate destination tree
python task_automator.py --source /path/to/Inbox --dest /path/to/Sorted

# Dry‑run – see what would happen without moving anything
python task_automator.py --dry-run

# Combine options
python task_automator.py --source ~/Desktop --dest ~/Organized --dry-run
```

### Custom mapping example  

```bash
export TASK_AUTOMATOR_MAPPING='{
    "pdf": "Docs",
    "epub": "Books",
    "png": "Pictures",
    "mp3": "Audio"
}'
python task_automator.py
```

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.7+ | Uses `pathlib`, f‑strings and type hints |
| Standard library only | No external dependencies, making the script portable |
| Unix‑like shell (or Windows PowerShell) | For the shebang (`#!/usr/bin/env python3`) and typical CLI usage |

## Ideas to extend  

| Idea | Sketch of implementation |
|------|--------------------------|
| **Recursive processing** | Walk the source tree (`Path.rglob("*")`) and optionally keep the original sub‑directory structure. |
| **“Other” folder for unknown extensions** | After the `else` block, move files with unmapped extensions to a configurable `Other` folder. |
| **Config file** | Read a YAML/JSON file (`~/.task_automator.yaml`) in addition to the env‑var for mapping and options. |
| **Undo/rollback** | Log every move to a temporary file and provide a `--undo` flag that reverses the last run. |
| **GUI front‑end** | Wrap the script with a tiny Tkinter or Electron UI for users who prefer clicking. |
| **Scheduled execution** | Install as a cron job / Windows Task Scheduler entry to keep the download folder tidy automatically. |
| **Logging to a file** | Add a `--log FILE` option and use the `logging` module for persistent audit trails. |
| **File name sanitisation** | Strip illegal characters, truncate long names, or add timestamps to avoid collisions. |
| **Integration with cloud storage** | After moving, optionally upload the file to a cloud bucket (e.g., AWS S3, Google Drive). |

Feel free to fork the script, adapt the mapping, and add any of the above features to fit your workflow! 🚀
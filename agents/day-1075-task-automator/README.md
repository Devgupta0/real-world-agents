# Task Automator  

Organize the files in any folder by their extensions with a single command.  

---

## The problem  

Every day we end up with a “dump” folder that contains a mixture of PDFs, images, spreadsheets, and random files without any structure. Manually creating sub‑folders and moving each file is tedious, error‑prone, and wastes valuable time.

---

## How it works  

`task_automator.py` walks through a **source** directory, determines the extension of each file, creates (if necessary) a sub‑folder named after that extension inside a **target** directory, and moves the file there.  

* Files without an extension are placed in a folder called `no_extension`.  
* Name collisions are handled by appending an incremental suffix (`file_1.txt`, `file_2.txt`, …).  
* Empty directories are left untouched.  
* Errors (e.g., permission problems) are logged but don’t abort the whole run.  
* A **dry‑run** mode shows what would happen without touching the filesystem.  
* Verbose logging gives a step‑by‑step view of the process.

The script uses only the Python standard library, so it works out‑of‑the‑box on any modern Python 3 installation.

---

## Usage  

```bash
# Basic usage – organize the current directory in‑place
python task_automator.py

# Specify a source folder and let the sorted folders be created inside it
python task_automator.py -s /path/to/downloads

# Organize /path/to/downloads and place the sorted folders in /path/to/sorted
python task_automator.py -s /path/to/downloads -t /path/to/sorted

# Show what would happen without moving any files
python task_automator.py -s /path/to/downloads -t /path/to/sorted --dry-run

# Enable detailed logging (debug level)
python task_automator.py -s /path/to/downloads -t /path/to/sorted --verbose

# Combine dry‑run and verbose for a safe preview
python task_automator.py -s /path/to/downloads --dry-run --verbose
```

**Help**

```bash
python task_automator.py -h
```

```
usage: task_automator.py [-s SOURCE] [-t TARGET] [--dry-run] [--verbose]

Organize files by extension.

optional arguments:
  -s SOURCE, --source SOURCE   Directory to scan for files. (default: .)
  -t TARGET, --target TARGET   Directory where sorted folders will be placed.
                               (default: same as source)
  --dry-run                    Print actions without moving files.
  --verbose                    Enable verbose output.
  -h, --help                   Show this help message and exit.
```

---

## Requirements  

| Requirement | Version / Details |
|-------------|-------------------|
| Python      | 3.7+ (uses `pathlib.Path.is_relative_to`, available from 3.9) |
| OS          | Any OS with a POSIX‑compatible filesystem (Linux, macOS, Windows) |
| External libs| None – only the Python standard library is used |

*If you are on Python 3.8 or earlier, replace `Path.is_relative_to` with a custom helper or upgrade your interpreter.*

---

## Ideas to extend  

| Feature | Description |
|---------|-------------|
| **Config file** | Load source/target paths, dry‑run flag, and logging preferences from a YAML/JSON file. |
| **GUI / TUI** | Provide a small graphical or terminal‑user interface (e.g., using `tkinter` or `curses`) for users who prefer click‑based interaction. |
| **Custom rules** | Allow users to map extensions to arbitrary folder names (e.g., `jpg → Images`, `pdf → Documents`). |
| **Undo support** | Keep a log of moved files and enable a “revert” command that restores the original layout. |
| **Parallel processing** | Speed up large directories by processing sub‑folders concurrently with `concurrent.futures`. |
| **File‑type detection** | Use `python-magic` to classify files by content when the extension is missing or misleading. |
| **Integration with cloud storage** | Add optional support to organize files directly in a mounted cloud drive (e.g., Google Drive, Dropbox). |
| **Scheduled runs** | Bundle the script with a cron job / Windows Task Scheduler entry to keep a folder tidy automatically. |

Feel free to fork the repository, add new features, and submit a pull request!
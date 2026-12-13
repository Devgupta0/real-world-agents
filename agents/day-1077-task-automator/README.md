# Task Automator  

A tiny Python utility that moves files older than a given number of days from a source directory into an archive directory. Perfect for cleaning up download folders, log directories, or any place where old files accumulate and waste space.

---

## The problem  

Every day many of us manually delete or move files that are “too old”.  
Doing this repeatedly:

* consumes valuable time  
* is error‑prone (you might delete the wrong file)  
* leaves the workspace cluttered  

Automation can eliminate the repetitive effort and keep directories tidy without constant attention.

---

## How it works  

1. **Argument parsing** – `argparse` reads the source, archive, age threshold, and optional `--dry-run` flag.  
2. **Path validation** – Ensures the source exists and is a directory; creates the archive directory if it does not exist.  
3. **Cut‑off calculation** – Determines the datetime that separates “new” from “old” (`now – days`).  
4. **File inspection** – Iterates over the source directory, checks each file’s modification time, and decides whether it should be archived.  
5. **Moving** –  
   * In normal mode, `shutil.move` physically relocates the file to the archive folder.  
   * With `--dry-run`, the script only prints what *would* happen, allowing safe testing.  
6. **Reporting** – Prints a summary of actions taken (or that none were taken in dry‑run mode).

The script is deliberately small, has no external dependencies beyond the Python standard library, and can be dropped into any environment with Python 3.6+.

---

## Usage  

```bash
# Basic usage – move files older than 30 days (default) from ./downloads to ./archive
python task_automator.py --source ./downloads --archive ./archive

# Specify a custom age threshold (e.g., 7 days)
python task_automator.py -s /var/log -a /var/log/old -d 7

# Dry‑run to see what would happen without moving anything
python task_automator.py -s . -a ./old -d 10 --dry-run

# Full help message
python task_automator.py -h
```

**Flag reference**

| Flag | Description |
|------|-------------|
| `-s, --source` | Path to the directory containing files to evaluate (required). |
| `-a, --archive` | Destination directory for old files (required). |
| `-d, --days` | Age threshold in days; files older than this are archived (default = 30). |
| `--dry-run` | Show the actions that would be taken without moving any files. |
| `-h, --help` | Show help and exit. |

---

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.6 or newer | Uses `pathlib`, f‑strings, and `datetime`. |
| Standard library only | No external packages to install. |
| Write permission on *source* and *archive* directories | Needed to move files and (if missing) create the archive folder. |

Install Python if it isn’t already available:

```bash
# Debian/Ubuntu
sudo apt-get install python3

# macOS (with Homebrew)
brew install python
```

Make the script executable (optional):

```bash
chmod +x task_automator.py
```

---

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive scanning** | Walk sub‑directories (`Path.rglob("*")`) to archive deep‑nested files. |
| **Config file support** | Read defaults from a YAML/JSON file so the CLI can be shorter. |
| **Logging** | Write a detailed log file (timestamps, successes, failures) using `logging`. |
| **Safety checks** | Prompt before overwriting files with the same name in the archive folder. |
| **Compression** | Zip archived files automatically to save even more space. |
| **Cross‑platform scheduling** | Bundle with a cron job (Linux/macOS) or Task Scheduler (Windows) for regular clean‑ups. |
| **GUI wrapper** | Tiny Tkinter/Qt front‑end for users who prefer a graphical interface. |
| **Dry‑run output to file** | Save the dry‑run report to `dry_run.txt` for audit purposes. |
| **Parallel processing** | Use `concurrent.futures` to handle very large directories faster. |

Feel free to fork the repository, add features, and share improvements! 🚀
# Task Automator  

A tiny Python script that instantly organizes the files in a folder by their file extensions.  
Perfect for clearing out a cluttered download folder, a project’s temporary directory, or any place where files accumulate without any order.

---  

## The problem  

Every day we spend minutes (or even hours) manually moving files into sub‑folders like `pdf/`, `jpg/`, `txt/`, etc.  
Doing it by hand is repetitive, error‑prone and breaks our flow.  

**Task Automator** eliminates the manual steps by scanning a directory and automatically placing each file into a folder that matches its extension.  

---

## How it works  

1. **Parse arguments** – source directory, optional target root, and a `--dry‑run` flag.  
2. **Iterate non‑recursively** over the entries in `source_dir`.  
3. Determine the file’s extension (`.txt` → `txt`). Files without an extension go to `no_extension`.  
4. Build the destination path `<target_root>/<extension>/<original_name>`.  
5. **Move** the file (or just print the intended move when `--dry‑run` is set).  
6. Errors are caught, printed to *stderr*, and the script continues with the next file.  

All operations are performed with the standard library (`argparse`, `pathlib`, `shutil`), so there are no external dependencies.

---

## Usage  

```bash
# Basic usage – organize the folder in‑place
python task_automator.py /path/to/downloads

# Dry‑run first to see what would happen
python task_automator.py --dry-run /path/to/downloads

# Move files into a different root directory
python task_automator.py --target /path/to/organized /path/to/downloads

# Combine dry‑run with a custom target
python task_automator.py --dry-run --target /tmp/preview /path/to/downloads
```

**Arguments**

| Argument | Description |
|----------|-------------|
| `source_dir` *(positional)* | Directory containing the files you want to organise. |
| `--target TARGET` | Destination root directory. If omitted, the script uses `source_dir` itself. |
| `--dry-run` | Only prints the actions that **would** be taken; no files are moved. |
| `-h, --help` | Show the help message and exit. |

---

## Requirements  

* Python 3.8+ (the script uses `pathlib.Path.resolve()` and f‑strings).  
* No third‑party libraries – everything runs with the standard library.  

Make the script executable (optional):

```bash
chmod +x task_automator.py
```

---

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive mode** | Walk sub‑directories recursively and keep the original folder hierarchy inside the target root. |
| **Custom grouping** | Allow a mapping file (e.g., `txt→documents`, `jpg→images`) to group extensions into logical categories. |
| **Conflict handling** | Detect name clashes and rename (e.g., `file (1).txt`) instead of overwriting. |
| **Logging** | Write a detailed log file (JSON or CSV) of all actions for audit purposes. |
| **GUI / TUI** | Wrap the script with a tiny graphical or terminal UI for users uncomfortable with the CLI. |
| **Cross‑platform shortcuts** | Package as a standalone executable with `PyInstaller` or as a Windows batch file / macOS Automator action. |
| **Undo feature** | Store a history of moves so the user can roll back if something goes wrong. |

Feel free to fork the repository and add any of these enhancements—or invent your own! Happy automating.
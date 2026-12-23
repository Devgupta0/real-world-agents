# Task Automator  

A tiny Python script that automatically organizes the files in a folder by their extensions.  
Perfect for cleaning up a Downloads folder, a project assets directory, or any place where files pile up.

---  

## The problem  

Every day we waste minutes (or even hours) manually sorting PDFs, images, spreadsheets, videos, etc.  
Doing it repeatedly is boring, error‑prone, and distracts from more valuable work.

## How it works  

1. **Collect files** from a *source* directory.  
2. **Determine the file’s extension** (case‑insensitive).  
3. **Map the extension** to a target sub‑folder using a built‑in dictionary or a custom JSON mapping supplied via the `FILE_TYPE_MAP` environment variable.  
4. **Move** each file into `target_root/<sub‑folder>/`.  
5. **Dry‑run mode** (`--dry-run`) prints the actions without touching the filesystem, letting you verify the plan first.  

The script is defensive: it creates missing directories, skips already‑organized folders, and reports any errors without crashing.

## Usage  

```bash
# Basic usage – organize the current folder in place
python task_automator.py .

# Organize a specific folder, leaving the original folder untouched
python task_automator.py /path/to/Downloads --target /path/to/Sorted

# See what would happen without moving any files
python task_automator.py /path/to/Downloads --dry-run

# Combine dry‑run with a custom destination
python task_automator.py /path/to/Downloads --target /path/to/Sorted --dry-run
```

### Custom file‑type mapping  

Set the `FILE_TYPE_MAP` environment variable to a JSON string that overrides or extends the default mapping:

```bash
export FILE_TYPE_MAP='{
    "md": "Documentation",
    "py": "Scripts",
    "json": "Data",
    "svg": "Graphics"
}'
python task_automator.py ~/projects
```

If `FILE_TYPE_MAP` is not defined, the script falls back to the built‑in `DEFAULT_MAP`.

## Requirements  

- **Python 3.8+** (uses `pathlib`, `argparse`, and type hints).  
- No external packages – everything is from the Python standard library.  

You can check your Python version with:

```bash
python --version
```

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive mode** | Walk sub‑directories and organise files at any depth (`os.walk`). |
| **Duplicate handling** | Detect name collisions and rename (e.g., `file (1).pdf`). |
| **Undo log** | Write a JSON log of moves so the operation can be rolled back. |
| **GUI/CLI wrapper** | Add a tiny Tkinter UI or a richer Click‑based CLI for better ergonomics. |
| **Scheduled runs** | Combine with `cron` (Linux/macOS) or Task Scheduler (Windows) to keep a folder tidy automatically. |
| **Integration with cloud storage** | After moving, optionally upload the organized folders to Dropbox, Google Drive, etc. |
| **Custom rules** | Support regex‑based matching or size‑based categorisation (e.g., “Large Videos”). |
| **Progress bar** | Show a tqdm progress bar for large batches. |
| **Logging** | Write actions to a log file with timestamps for audit purposes. |

Feel free to fork the repository, add features, and share your improvements!
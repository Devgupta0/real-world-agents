# Task Automator  

A tiny Python script that instantly tidies up a folder by moving files into categorized sub‑folders (Images, Documents, Audio, …).  
Perfect for eliminating the “desktop‑clutter” routine that steals minutes—or hours—every day.

---  

## The Problem  

Every day we end up with a folder (Downloads, Desktop, a project’s `assets/` directory, …) that slowly becomes a chaotic mix of pictures, PDFs, zip archives, scripts, etc. Manually creating sub‑folders and dragging each file into the right place is repetitive, error‑prone, and wastes valuable time.

## How It Works  

1. **Scan** the supplied *source* directory.  
2. **Classify** each file based on its extension using a built‑in `EXTENSION_MAP`.  
3. **Create** a destination sub‑folder for the matching category (e.g. `Images`, `Documents`).  
4. **Move** the file there.  
   * If a file with the same name already exists, a numeric suffix (`_1`, `_2`, …) is appended to avoid overwriting.  
5. **Report** a concise summary and any errors that occurred.  

The script is deliberately defensive: errors on individual files are logged but do **not** abort the whole run. A `--dry‑run` flag lets you preview actions before any changes are made.

## Usage  

```bash
# Basic usage – organize the folder in‑place
python task_automator.py /path/to/your/folder
```

```bash
# Dry run – see what would happen without moving anything
python task_automator.py --dry-run /path/to/your/folder
```

```bash
# Organize into a different root directory (keeps the source untouched)
python task_automator.py --target /path/to/organized /path/to/your/folder
```

```bash
# Combine dry‑run with a custom target
python task_automator.py --dry-run --target /tmp/preview /path/to/your/folder
```

```bash
# Show the help message
python task_automator.py -h
```

### Command‑line arguments  

| Flag | Description |
|------|-------------|
| `source` (positional) | Path to the directory whose contents will be organized. |
| `--target TARGET` | Destination root for the organized files. Defaults to the same directory as `source`. |
| `--dry-run` | Only prints the actions that *would* be taken; no files are moved. |
| `-h, --help` | Show the built‑in help. |

## Requirements  

- **Python 3.8+** (uses `pathlib`, f‑strings, and `defaultdict`).  
- No external libraries – everything relies on the Python Standard Library (`argparse`, `shutil`, `os`, `sys`, `collections`).  

```bash
# Verify your Python version
python --version   # → must be ≥ 3.8
```

## Ideas to Extend  

| Idea | Why it’s useful | Quick hint |
|------|----------------|------------|
| **Custom extension mapping** | Different projects may need bespoke categories (e.g., “Design” for `.psd`, `.ai`). | Load a JSON/YAML file and merge it with `EXTENSION_MAP`. |
| **Recursive mode** | Organize not only the top‑level files but also those hidden in sub‑folders. | Add a `--recursive` flag and walk the tree with `Path.rglob('*')`. |
| **Undo log** | Provide a way to revert the operation (e.g., after a mistaken run). | Write a CSV/JSON log of *source → destination* moves and implement a `--undo` command. |
| **GUI front‑end** | Make the tool accessible to non‑technical users. | Wrap the script with `tkinter` or a lightweight Electron app. |
| **Integration with cloud storage** | Clean up a synced Dropbox/Google Drive folder automatically. | Accept a remote path (via `rclone` mount) or expose the logic as a small API. |
| **Parallel processing** | Speed up moving thousands of files on SSDs. | Use `concurrent.futures.ThreadPoolExecutor` for independent file moves. |
| **Conflict resolution strategies** | Let the user decide whether to keep the newest, oldest, or rename. | Add a `--conflict {keep,overwrite,rename}` option. |
| **Logging to file** | Keep a persistent record for audit purposes. | Configure Python’s `logging` module with a `FileHandler`. |

Feel free to fork, tweak, and share your own enhancements! 🎉
# Task Automator  

A tiny command‑line tool that archives (or copies, in dry‑run mode) files older than a given age from a source directory to an archive directory. Keep your working folders tidy automatically.

---  

## The problem  

Every day many of us spend valuable minutes (or even hours) manually cleaning up old files that are no longer needed in the active workspace.  
- Forgetting to delete them leads to cluttered directories.  
- Deleting the wrong file can cause data loss.  
- Doing it manually is repetitive and error‑prone.

**Task Automator** solves this by moving (or just previewing) files that exceed a configurable age threshold, letting you focus on the work that really matters.

---  

## How it works  

1. **Parse arguments** – source folder, destination folder, age limit (days) and an optional `--dry‑run` flag.  
2. **Validate directories** – ensure the source exists, create the destination if needed.  
3. **Determine the cutoff datetime** – current time minus the age limit.  
4. **Scan the source** – collect all regular files whose *modification time* is older than the cutoff.  
5. **Archive** –  
   * In **dry‑run** mode, print what would be moved.  
   * Otherwise, `shutil.move()` each file to the destination and report success or errors.  

All operations are logged to stdout (or stderr for warnings/errors), making the script suitable for both interactive use and cron jobs.

---  

## Usage  

```bash
# Move files older than 30 days from ./src to ./archive
python task_automator.py -s ./src -d ./archive -a 30

# Use the default age (30 days) and a different destination
python task_automator.py --source /path/to/source --dest /path/to/archive

# Dry‑run: see what would happen without moving any files
python task_automator.py -s ./src -d ./archive --dry-run

# Archive files older than 90 days
python task_automator.py -s /var/logs -d /backup/logs -a 90
```

*All flags correspond to the `argparse` definitions in the script.*

---  

## Requirements  

- Python 3.8+ (uses `pathlib`, `datetime`, `shutil`, and type‑annotated lists).  
- No external dependencies – only the Python standard library.  

You can run the script directly after giving it execute permission:

```bash
chmod +x task_automator.py
./task_automator.py -s src -d dst
```

---  

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Config file** | Load default source/destination/age from a YAML/JSON file so the CLI can be shorter. |
| **Recursive scan** | Add a `--recursive` flag to process sub‑directories while preserving the folder hierarchy in the archive. |
| **Copy instead of move** | Provide a `--copy` mode for backup scenarios where the original files must stay in place. |
| **Logging to file** | Integrate the `logging` module to write detailed logs (including timestamps) to a log file. |
| **Parallel processing** | Use `concurrent.futures.ThreadPoolExecutor` to move many files concurrently on fast disks. |
| **File‑type filter** | Allow `--pattern "*.log"` or similar glob patterns to target specific file types. |
| **Safety checks** | Prompt before overwriting an existing file in the destination or automatically rename duplicates. |
| **Integration with cloud storage** | Extend the destination handling to upload files to S3, Google Drive, etc., via their SDKs. |
| **Systemd timer / cron wrapper** | Provide a ready‑to‑use unit file or crontab snippet for scheduled clean‑ups. |
| **GUI front‑end** | A tiny Tkinter/Qt wrapper for users who prefer a graphical interface. |

Feel free to fork the repository and start hacking – the script is intentionally minimal so you can adapt it to any workflow!
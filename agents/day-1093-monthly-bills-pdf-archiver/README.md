# Monthly Bills PDF Archiver  

A tiny command‑line utility that scans a folder (by default your **Downloads** directory) for PDF statements, extracts the month and year from each filename, and moves the files into a tidy, year‑/month‑based archive under **~/Documents/Bills**.  

---

## The problem  

Utility, phone, credit‑card, and other recurring‑billing PDFs pile up in the Downloads folder.  
Finding the March 2023 water bill or the December 2022 credit‑card statement becomes a tedious hunt—especially when you need them for budgeting, tax preparation, or expense reporting.

---

## How it works  

1. **Locate PDFs** – Lists every `.pdf` file in the source directory (non‑recursive).  
2. **Parse date** – Uses a regular‑expression‑driven parser that recognises many common naming patterns, e.g.  
   * `March_2023.pdf`  
   * `Mar 23.pdf`  
   * `2023-03.pdf`  
   * `03_2023.pdf`  
   * any mixture where a month name/abbreviation and a 2‑ or 4‑digit year appear consecutively.  
3. **Build destination** – Creates the folder `~/Documents/Bills/<YEAR>/<MONTH_NUMBER>/` if it does not already exist.  
4. **Move the file** –  
   * If a file with the same name already exists, a timestamp suffix is added to avoid overwriting.  
   * A `--dry-run` flag lets you preview the moves without touching the filesystem.  
5. **Idempotent** – Running the script repeatedly is safe; already‑archived files are simply ignored.

---

## Usage  

```bash
# Archive all matching PDFs using the defaults (source=~/Downloads, dest=~/Documents/Bills)
$ python3 monthly_bills_archiver.py
```

```bash
# Specify a custom source directory and a custom destination root
$ python3 monthly_bills_archiver.py --source /path/to/inbox --dest /path/to/archive_root
```

```bash
# Preview what would happen without moving any files
$ python3 monthly_bills_archiver.py --dry-run
```

```bash
# Show the full help message
$ python3 monthly_bills_archiver.py --help
```

### Argument reference  

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--source` | `str` | `~/Downloads` | Directory to scan for PDF files. |
| `--dest`   | `str` | `~/Documents/Bills` | Root of the archive folder hierarchy. |
| `--dry-run`| *store_true* | `False` | Print the actions that **would** be taken without moving files. |

---

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.8+ | Uses `pathlib`, f‑strings, and type hints. |
| Standard library only | No external packages needed (`argparse`, `os`, `re`, `shutil`, `datetime`, `pathlib`). |
| A POSIX‑like filesystem (Linux/macOS) or Windows with a compatible Python installation | The script works on any OS where Python can access the file system. |

---

## Ideas to extend  

| Idea | How it could be implemented |
|------|-----------------------------|
| **Recursive scan** | Walk sub‑directories with `Path.rglob("*.pdf")` to catch PDFs stored in nested folders. |
| **Config file** | Read defaults from a `~/.monthly_bills_archiver.yaml` (e.g., source/dest paths, ignore patterns). |
| **Logging** | Add the `logging` module to write detailed operation logs to a file for audit trails. |
| **Duplicate detection** | Compute a hash (e.g., SHA‑256) of each PDF and skip moving if an identical file already exists in the target folder. |
| **GUI / TUI** | Wrap the core logic in a tiny `tkinter` or `curses` interface for users uncomfortable with the terminal. |
| **Email notification** | Send a summary email (via `smtplib`) after each run, listing moved files and any errors. |
| **Support other document types** | Extend `parse_month_year` to handle `.xlsx`, `.csv`, or image files that also contain monthly statements. |
| **Custom naming scheme** | Allow a `--format` flag to define the destination pattern, e.g., `--format "{year}/{month_name}"`. |
| **Integration with cloud storage** | After moving locally, automatically upload the archive folder to a cloud provider (Dropbox, Google Drive, etc.) using their APIs. |

Feel free to fork, tweak, and adapt the script to match your personal workflow! 🎉
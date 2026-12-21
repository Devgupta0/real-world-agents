# Monthly Bill PDF Organizer  

A tiny command‑line tool that automatically sorts your utility and credit‑card PDF statements into a clean, year‑/‑month folder hierarchy.

---

## The problem  

PDF statements accumulate in the **Downloads** folder.  
Finding the right month’s bill for budgeting, tax prep, or expense tracking becomes a painful hunt through a sea of files.

---

## How it works  

1. **Scan a source folder** (default: `~/Downloads`) for files ending in `.pdf` or `.PDF`.  
2. **Parse the filename** to extract a year and month.  
   - Recognised patterns (case‑insensitive):  
     - `YYYY-MM` / `YYYY_MM` / `YYYYMM` (e.g. `2023-01-Utility.pdf`)  
     - `YYYY-MonthName` (e.g. `2023_January.pdf`)  
     - `MonthName-YYYY` (e.g. `January_2023_CreditCard.pdf`)  
     - `YYYYMMDD` (e.g. `20230115_Statement.pdf`) – month taken from the middle two digits.  
3. **Create a destination tree** (`~/Documents/Bills/<year>/<MM>/` by default).  
4. **Move the file** into the appropriate folder.  
5. If **dry‑run** mode is enabled, the script only prints the actions it *would* take.

All of this is done with the Python standard library—no external dependencies.

---

## Usage  

```bash
# Default run: scans ~/Downloads and organizes into ~/Documents/Bills
python3 bill_organizer.py
```

```bash
# Specify a custom source folder and destination, and see a preview first
python3 bill_organizer.py --source /tmp --dest ~/Bills --dry-run
```

```bash
# Show the help text
python3 bill_organizer.py --help
```

**Command‑line flags**

| Flag | Description |
|------|-------------|
| `--source <path>` | Folder to scan for PDFs (default: `~/Downloads`). |
| `--dest <path>`   | Base folder where organized PDFs will be placed (default: `~/Documents/Bills`). |
| `--dry-run`       | Print planned moves without actually moving any files. |

---

## Requirements  

* Python 3.7+ (uses `pathlib`, f‑strings, and type hints).  
* No third‑party packages – only the standard library.

---

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive scan** | Walk sub‑directories of the source folder instead of only the top level. |
| **Config file** | Allow a JSON/YAML file to define custom filename patterns or destination roots. |
| **Rename on move** | Optionally rename files to a canonical format like `YYYY-MM-<original>.pdf`. |
| **Log file** | Write actions (or errors) to a log for audit trails. |
| **GUI wrapper** | Small Tkinter or Electron front‑end for users uncomfortable with the CLI. |
| **Support other formats** | Add handling for `.csv` or `.xlsx` statements. |
| **Duplicate detection** | Detect and skip files that already exist in the target location. |

Feel free to fork, tweak, or contribute! Happy organizing.
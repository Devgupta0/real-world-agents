# Daily Expense CSV Merger

## The problem
Personal finance tracking is often scattered across multiple apps. Each app exports its own CSV file (coffee, transit, groceries, etc.), resulting in a fragmented view of daily spending. Manually opening each file, copying rows, and removing duplicates is tedious and error‑prone.

## How it works
The script:

1. **Scans** a user‑specified folder for every `*.csv` file.  
2. **Reads** each CSV, extracts its header and rows.  
3. **Unifies** the column set across all files (keeps only the columns that appear in *every* CSV).  
4. **Reorders** rows from each file to match the unified header order.  
5. **Deduplicates** rows based on the full row content, preserving the first occurrence.  
6. **Sorts** the final list by the first column (assumed to be a date or otherwise sortable string).  
7. **Writes** a single merged CSV (or just prints actions in dry‑run mode).

All operations are performed with clear error handling, so you know exactly why a merge might fail (missing folder, no CSVs, mismatching columns, etc.).

## Usage
```bash
# Basic merge – all CSVs in ~/expenses/ become merged_expenses.csv in the cwd
python daily_expense_csv_merger.py --input-dir ~/expenses/

# Specify a custom output location
python daily_expense_csv_merger.py --input-dir ~/expenses/ --output ~/reports/2024/merged.csv

# Dry‑run – see which files would be processed without writing anything
python daily_expense_csv_merger.py --input-dir ~/expenses/ --dry-run
```

### Command‑line flags

| Flag | Description | Example |
|------|-------------|---------|
| `--input-dir PATH` | **Required.** Folder containing the CSV files to merge. | `--input-dir ./my_exports` |
| `--output FILE` | Destination file for the merged CSV. Defaults to `merged_expenses.csv` in the current directory. | `--output ./merged.csv` |
| `--dry-run` | Show what would happen (files detected, output path) without creating any files. | `--dry-run` |
| `-h, --help` | Show the help message and exit. | `-h` |

## Requirements
- Python 3.8+  
- Standard library only (`argparse`, `csv`, `pathlib`, `os`, `sys`, `typing`).  
- No external dependencies.

## Ideas to extend
- **Automatic date parsing** – detect common date formats and sort chronologically rather than string‑wise.  
- **Column mapping** – allow the user to provide a JSON/YAML map to rename or merge columns (e.g., “Amount” vs. “Cost”).  
- **API integration** – push the merged CSV to a budgeting service (e.g., YNAB, Mint) using an API key (`EXPENSE_MERGER_API_KEY`).  
- **Incremental merges** – store a hash of processed files to avoid re‑processing unchanged CSVs.  
- **GUI / TUI** – a small graphical or terminal UI for selecting the input folder and previewing merged rows before saving.  
- **Multi‑format support** – extend the parser to handle Excel (`.xlsx`) or JSON exports in addition to CSV.
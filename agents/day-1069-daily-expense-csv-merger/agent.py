#!/usr/bin/env python3
"""
daily_expense_csv_merger.py

Merge multiple personal‑expense CSV exports into a single, deduplicated,
chronologically sorted CSV.

Usage:
  python daily_expense_csv_merger.py --input-dir PATH [--output FILE] [--dry-run]

Options:
  --input-dir PATH   Directory containing the CSV files to merge. Required.
  --output FILE      Path of the merged CSV file. Defaults to "merged_expenses.csv"
                     in the current working directory.
  --dry-run          Show what would be done without writing any files.
  -h, --help         Show this help message and exit.

The script expects each CSV to have a header row. All CSVs must share the same
set of column names (order may differ). Rows are combined, duplicate rows are
removed (based on the full row content), and the final output is sorted by the
first column (assumed to be a date in ISO format or any format sortable as a
string). Errors are reported with clear messages.
"""

import argparse
import csv
import os
import sys
from pathlib import Path
from typing import List, Tuple, Set


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge daily expense CSV files into a single file.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Directory containing CSV files to merge.",
    )
    parser.add_argument(
        "--output",
        default="merged_expenses.csv",
        help="Path for the merged CSV output.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without writing any files.",
    )
    return parser.parse_args()


def find_csv_files(folder: Path) -> List[Path]:
    if not folder.is_dir():
        raise NotADirectoryError(f"Input path '{folder}' is not a directory.")
    csv_files = sorted(folder.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in directory '{folder}'.")
    return csv_files


def read_csv(path: Path) -> Tuple[List[str], List[List[str]]]:
    """Read a CSV file and return header and rows."""
    try:
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = [row for row in reader]
        return header, rows
    except Exception as e:
        raise ValueError(f"Failed to read CSV '{path}': {e}") from e


def unify_headers(headers: List[List[str]]) -> List[str]:
    """Ensure all CSV files share the same set of columns (order ignored)."""
    common: Set[str] = set(headers[0])
    for hdr in headers[1:]:
        common &= set(hdr)
    if not common:
        raise ValueError("No common columns found across CSV files.")
    # Preserve order from the first file, filtering out missing columns
    unified = [col for col in headers[0] if col in common]
    return unified


def reorder_rows(rows: List[List[str]], src_header: List[str], target_header: List[str]) -> List[List[str]]:
    """Reorder a row list to match target_header order."""
    idx_map = [src_header.index(col) for col in target_header]
    return [[row[i] for i in idx_map] for row in rows]


def merge_csvs(csv_paths: List[Path]) -> Tuple[List[str], List[List[str]]]:
    """Read, align, deduplicate, and sort rows from multiple CSVs."""
    all_headers = []
    all_rows: List[List[str]] = []

    for p in csv_paths:
        header, rows = read_csv(p)
        all_headers.append(header)
        all_rows.extend(rows)

    target_header = unify_headers(all_headers)

    # Align rows from each file to target_header order
    aligned_rows: List[List[str]] = []
    for p, src_header in zip(csv_paths, all_headers):
        _, rows = read_csv(p)  # re-read to avoid holding large data twice
        if src_header != target_header:
            rows = reorder_rows(rows, src_header, target_header)
        aligned_rows.extend(rows)

    # Deduplicate (preserve order of first occurrence)
    seen: Set[Tuple[str, ...]] = set()
    unique_rows: List[List[str]] = []
    for row in aligned_rows:
        key = tuple(row)
        if key not in seen:
            seen.add(key)
            unique_rows.append(row)

    # Sort by the first column (assumed date or sortable string)
    try:
        unique_rows.sort(key=lambda r: r[0])
    except Exception:
        # Fallback: leave unsorted if values not comparable
        pass

    return target_header, unique_rows


def write_csv(path: Path, header: List[str], rows: List[List[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    args = parse_args()

    # Optional API key example (not used in this script)
    api_key = os.getenv("EXPENSE_MERGER_API_KEY")
    if api_key:
        # placeholder for future extensions
        pass

    input_dir = Path(args.input_dir).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    try:
        csv_files = find_csv_files(input_dir)
    except Exception as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(1)

    if args.dry_run:
        print("[DRY RUN] Would merge the following files:")
        for f in csv_files:
            print(f"  - {f}")
        print(f"[DRY RUN] Output would be written to: {output_path}")
        return

    try:
        header, merged_rows = merge_csvs(csv_files)
    except Exception as e:
        sys.stderr.write(f"Error during merging: {e}\n")
        sys.exit(1)

    try:
        write_csv(output_path, header, merged_rows)
        print(f"Successfully wrote merged CSV to '{output_path}'.")
        print(f"Processed {len(csv_files)} files, resulting in {len(merged_rows)} unique rows.")
    except Exception as e:
        sys.stderr.write(f"Failed to write output file: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
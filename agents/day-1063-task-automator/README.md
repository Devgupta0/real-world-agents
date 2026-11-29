# Task Automator  

A tiny CLI utility that tidies up a folder by moving files into sub‑folders based on their extensions.

---

## The problem  

Every day we download or generate a handful of files that end up scattered in a single directory (e.g. `~/Downloads`).  
Manually creating folders like *pdf*, *jpg*, *txt*, etc., and moving each file is repetitive and wastes time.  

**Task Automator** solves this by automatically organizing the contents of a directory with a single command.

---

## How it works  

1. **Discovery** – The script walks the *source* directory (optionally recursively) and collects all regular files.  
2. **Grouping** – Files are grouped by their lower‑cased extension. Files without an extension go into a folder called `no_extension`.  
3. **Filtering** – Extensions listed with `--ignore` are skipped.  
4. **Execution** – For each group a target folder `<extension>` is created (if it does not already exist) and the files are moved there.  
5. **Dry‑run mode** – With `--dry-run` the script only prints what would happen, leaving the filesystem untouched.  

All of this is done with the Python standard library only (`pathlib`, `shutil`, `argparse`, `os`, `sys`).

---

## Usage  

```bash
# Show help
python task_automator.py --help
```

### Basic organization (in‑place)

```bash
# Organise the ~/Downloads folder, creating sub‑folders inside it
python task_automator.py ~/Downloads
```

### Dry‑run first

```bash
# See what would happen without moving any files
python task_automator.py ~/Downloads --dry-run
```

### Specify a different destination

```bash
# Move files from ~/Downloads into ~/Organised
python task_automator.py ~/Downloads --target ~/Organised
```

### Recursive walk

```bash
# Walk sub‑folders of the source directory as well
python task_automator.py ~/Downloads --recursive
```

### Ignore specific extensions

```bash
# Do not touch .tmp and .log files
python task_automator.py ~/Downloads --ignore tmp log
```

### Combine flags

```bash
python task_automator.py ~/Downloads \
    --target ~/Organised \
    --recursive \
    --ignore tmp log \
    --dry-run
```

---

## Requirements  

| Requirement | Description |
|-------------|-------------|
| **Python**  | Python 3.8+ (the script uses only the standard library) |
| **OS**      | Any OS that can run Python (Linux, macOS, Windows) |
| **Permissions** | Read permission on the source directory and write permission on the target directory |

Optional environment variable:  

| Variable | Purpose | Default |
|----------|---------|---------|
| `TASK_AUTOMATOR_LOG_LEVEL` | Controls the verbosity of the internal logger (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |

---

## Ideas to extend  

- **Config file** – Support a YAML/JSON file for recurring options (ignore list, target path, etc.).  
- **Custom folder names** – Allow mapping extensions to arbitrary folder names (e.g. `jpg → Images`).  
- **Parallel processing** – Use `concurrent.futures` to speed up moves on very large collections.  
- **Undo feature** – Record moves in a log file and provide a `--undo` flag to revert the last run.  
- **GUI front‑end** – Wrap the script with a minimal Qt/Tkinter interface for users uncomfortable with the CLI.  
- **Integration with cloud storage** – Add optional support for moving files to S3, Google Drive, etc., via their SDKs.  

Feel free to fork, tweak, and share your improvements!
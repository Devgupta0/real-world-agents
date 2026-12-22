# Task Automator  

A tiny CLI tool that automatically sorts files into sub‑folders based on their extensions.

---  

## The problem  

Every day we download a mix of PDFs, images, archives, etc. into a single folder (often `~/Downloads`).  
Manually creating sub‑folders (`pdf/`, `jpg/`, `zip/` …) and moving each file is tedious and wastes precious time.

## How it works  

1. **Scan** a source directory (default: the current working directory).  
2. **Determine** each file’s extension (case‑insensitive).  
3. **Create** a matching sub‑folder inside the destination directory on‑the‑fly (`pdf/`, `png/`, `no_extension/`, …).  
4. **Move** the file into that folder.  
5. Optional **dry‑run** mode prints the actions without touching the filesystem.  
6. Hidden files can be ignored with `--skip‑hidden`.  
7. You can limit processing to a whitelist of extensions via `-e`.

All behaviour is controlled through command‑line arguments; no secrets or hard‑coded paths are required.

## Usage  

```bash
# Show the help page
python task_automator.py -h
```

### Basic sorting (source = current folder, destination = current folder)

```bash
python task_automator.py
```

### Sort everything from ~/Downloads into ~/Sorted, **dry‑run** first

```bash
python task_automator.py -s ~/Downloads -d ~/Sorted --dry-run
```

### Actually move the files after confirming the dry‑run

```bash
python task_automator.py -s ~/Downloads -d ~/Sorted
```

### Process only PDFs and images, ignore hidden files

```bash
python task_automator.py -s ~/Downloads -d ~/Sorted \
    -e pdf jpg jpeg png --skip-hidden
```

### Use a custom destination while keeping the source untouched

```bash
python task_automator.py -s ~/Downloads -d ~/Sorted
```

### Example output (dry‑run)

```
[DRY‑RUN] Would move: /home/user/Downloads/report.pdf → /home/user/Sorted/pdf/report.pdf
[DRY‑RUN] Would move: /home/user/Downloads/photo.jpg → /home/user/Sorted/jpg/photo.jpg
[INFO] No files matched the criteria.
```

### Example output (real run)

```
[MOVED] /home/user/Downloads/report.pdf → /home/user/Sorted/pdf/report.pdf
[MOVED] /home/user/Downloads/photo.jpg → /home/user/Sorted/jpg/photo.jpg
```

## Requirements  

| Requirement | Reason |
|-------------|--------|
| Python 3.8+ | Uses `pathlib`, type hints, and f‑strings |
| Standard library only (`argparse`, `os`, `shutil`, `sys`, `pathlib`) | No external dependencies, easy to run anywhere |
| Executable permission (optional) | `chmod +x task_automator.py` to run as `./task_automator.py` |

## Ideas to extend  

- **Recursive mode** – walk sub‑directories and organise files found anywhere under the source tree.  
- **Conflict resolution** – automatically rename duplicates (e.g., `file (1).pdf`).  
- **Config file** – allow a YAML/JSON file to store default source/destination, extensions, etc.  
- **Logging** – write a detailed log file (timestamp, actions, errors) for audit purposes.  
- **GUI wrapper** – tiny Tkinter/Qt front‑end for users uncomfortable with the CLI.  
- **Integration with cloud storage** – move files directly to a mounted Google Drive or Dropbox folder.  
- **Custom categorisation** – map extensions to human‑readable categories (`image`, `document`, `archive`).  
- **Parallel processing** – use `concurrent.futures` to speed up moving large batches on SSDs.  

Feel free to fork, tweak, and share your own improvements! Happy automating.
# Task Automator  

A tiny CLI utility that scans a folder, moves files older than a given age to an archive directory, optionally zips them, and can upload the zip to a remote endpoint.  

---  

## The problem  

Every day many of us let old downloads, logs, or temporary files accumulate in the same folder. Manually locating files older than a certain number of days, moving them to an archive, and optionally compressing or uploading them wastes valuable time and is error‑prone.  

## How it works  

1. **Scan** the *source* directory for regular files whose modification time is older than the user‑specified age (default = 30 days).  
2. **Move** each matching file into the *archive* directory (created automatically if it does not exist).  
3. **Optional – Zip**: If `--zip` is supplied, the script creates a timestamped ZIP file containing everything that now resides in the archive directory.  
4. **Optional – Upload**: With `--upload`, the newly‑created ZIP is POSTed to a remote HTTP endpoint. The endpoint URL and API key are taken from the environment variables `TA_UPLOAD_URL` and `TA_API_KEY`.  
5. **Dry‑run mode** (`--dry-run`) lets you preview all actions without touching the filesystem or the network.  

All arguments are validated, and any error is reported with a clear message before the script exits.  

---  

## Usage  

```bash
python task_automator.py [-h] [--dry-run] [--upload] [--age DAYS] [--zip] source_dir archive_dir
```

| Flag | Description |
|------|-------------|
| `source_dir` | Directory to scan for old files (required). |
| `archive_dir` | Destination directory where old files will be moved (required). |
| `--age DAYS` | Minimum file age (in days) to be considered “old”. Default = 30. |
| `--dry-run` | Show what would happen without moving or creating files. |
| `--zip` | After moving, pack the archive directory into a ZIP file. |
| `--upload` | Upload the created ZIP to a remote endpoint (requires `--zip`). |

### Real‑world examples  

```bash
# 1️⃣ Archive files older than 30 days from ~/Downloads to ~/Archives
python task_automator.py ~/Downloads ~/Archives --age 30
```

```bash
# 2️⃣ Same as above, but only see what would be done (no changes)
python task_automator.py ~/Downloads ~/Archives --age 30 --dry-run
```

```bash
# 3️⃣ Move, zip, and upload the archive
#    (Make sure TA_UPLOAD_URL and TA_API_KEY are exported in your shell)
export TA_UPLOAD_URL="https://example.com/api/upload"
export TA_API_KEY="my-secret-key"

python task_automator.py ~/Downloads ~/Archives --age 30 --zip --upload
```

```bash
# 4️⃣ Use a custom age and keep the files locally (no zip, no upload)
python task_automator.py /var/log /var/old_logs --age 90
```

---  

## Requirements  

| Dependency | Reason |
|------------|--------|
| Python 3.8+ | Core language runtime. |
| `requests` (optional) | Required only when `--upload` is used for HTTP POST. Install with `pip install requests`. |
| Standard library modules (`argparse`, `datetime`, `os`, `shutil`, `zipfile`, `pathlib`, `sys`) | No extra installation needed. |

You can install the optional dependency via:

```bash
pip install requests
```

---  

## Ideas to extend  

1. **Config file support** – read defaults (age, archive path, upload URL) from a YAML/JSON file.  
2. **Recursive scanning** – add a `--recursive` flag to walk sub‑directories.  
3. **Different compression formats** – allow `--tar`, `--gz`, or `--7z` in addition to ZIP.  
4. **Parallel moves** – speed up large batches with `concurrent.futures`.  
5. **Retention policy** – automatically delete archives older than *N* days.  
6. **Logging** – write a detailed log file (JSON or plain text) for audit trails.  
7. **Authentication methods** – support API keys, OAuth tokens, or client certificates for uploads.  
8. **Progress bar** – integrate `tqdm` to show progress when moving many files.  

Feel free to fork the script, add features, and share improvements!
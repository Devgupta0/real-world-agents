# Task Automator – Simple File‑Organizer  

A tiny utility that scans a source directory and moves (or copies) files into sub‑folders of a destination directory based on their file extensions.

---

## The problem  

Every day many of us download a handful of files (documents, images, archives, …) into a single “Downloads” folder.  
Manually sorting them into appropriate sub‑folders wastes time, creates clutter, and makes it harder to locate what you need later.

---

## How it works  

`task_automator.py` is a **pure‑standard‑library** Python script that:

1. **Validates** the source and destination paths.  
2. **Optionally filters** files by a comma‑separated list of extensions.  
3. **Creates** a sub‑folder for each extension inside the destination directory (`txt`, `jpg`, `pdf`, …). Files without an extension go to `no_ext`.  
4. **Moves** (default) or **copies** each file into its target folder.  
5. Supports a **dry‑run** mode that prints the actions without touching the filesystem.  

All configuration is supplied via command‑line arguments or environment variables – no hard‑coded secrets.

---

## Usage  

```bash
# Show the help message
python task_automator.py --help
```

### Basic examples  

| Goal | Command |
|------|---------|
| **Dry‑run** – see what would happen without changing anything | `python task_automator.py --src ./downloads --dst ./sorted --dry-run` |
| **Move** files (default behaviour) | `python task_automator.py --src ./downloads --dst ./sorted` |
| **Copy** files instead of moving them | `python task_automator.py --src ./downloads --dst ./sorted --copy` |
| Process **only** `.txt` and `.jpg` files | `python task_automator.py --src ./downloads --dst ./sorted --exts .txt,.jpg` |
| Combine options: copy only PDFs, dry‑run first | `python task_automator.py --src ./downloads --dst ./sorted --exts pdf --copy --dry-run` |

**Argument reference**

| Flag | Description |
|------|-------------|
| `--src PATH` | **Required.** Source directory containing the files to organize. |
| `--dst PATH` | **Required.** Destination directory where sub‑folders will be created. |
| `--move` | Move files (default). Mutually exclusive with `--copy`. |
| `--copy` | Copy files instead of moving them. |
| `--dry-run` | Print planned actions without modifying the filesystem. |
| `--exts "list"` | Comma‑separated list of extensions to include (e.g. `.txt,.jpg`). If omitted, **all** files are processed. |

---

## Requirements  

* **Python 3.8+** (the script uses only the standard library: `argparse`, `os`, `shutil`, `sys`, `pathlib`).  
* No external dependencies or environment variables are needed.  

---

## Ideas to extend  

| Idea | Description |
|------|-------------|
| **Recursive scan** | Add an option to descend into sub‑directories of the source folder. |
| **Custom folder naming** | Allow a template (e.g., `"{ext}_files"` or date‑based folders) instead of the simple `ext` name. |
| **Conflict handling** | Prompt or auto‑rename when a target file already exists (e.g., add a suffix or timestamp). |
| **Logging** | Write a detailed log file (JSON or plain text) for audit trails. |
| **GUI / TUI** | Wrap the script in a minimal graphical or terminal UI for less‑technical users. |
| **Parallel processing** | Use `concurrent.futures` to speed up copying large batches on SSDs. |
| **Integration with cloud storage** | Add optional support for moving/copying to S3, Google Drive, etc., via environment‑provided credentials. |

Feel free to fork the repository and tailor the tool to your workflow!
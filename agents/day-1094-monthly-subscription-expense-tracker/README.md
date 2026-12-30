# Monthly Subscription Expense Tracker  

A tiny CLI tool that helps you keep an eye on recurring subscription services so you never get surprised by an unexpected charge again.

---

## The problem  

Many of us sign up for streaming, SaaS, and other recurring services. Over time the list grows, and it’s easy to forget:

* Which services we’re paying for  
* How much each one costs  
* What day of the month they charge us  

The result? Over‑budgeting, duplicate subscriptions, and surprise charges on the credit‑card statement.

---

## How it works  

The script stores every subscription as a JSON object in a file in your home directory:

```
~/.monthly_subscriptions.json
```

Each entry contains:

| Field | Meaning |
|-------|---------|
| `cost` | Monthly price (rounded to two decimals) |
| `day`  | Billing day of the month (1‑31) |
| `added`| UTC timestamp when the entry was created |

The CLI offers four sub‑commands (`add`, `remove`, `list`, `total`).  
If the environment variable `SUBS_TRACKER_WEBHOOK` is set, the script will POST a tiny JSON payload to that URL whenever a subscription is added or removed (uses the optional **requests** library).

All write operations go through a *atomic* write‑to‑tmp‑then‑replace pattern, and a `--dry-run` flag lets you preview changes without touching the data file.

---

## Usage  

```bash
# Add a new subscription
python tracker.py add --name Netflix --cost 15.99 --day 15

# Add with a dry‑run (no file modification)
python tracker.py add --dry-run --name Spotify --cost 9.99 --day 1

# List everything you are tracking
python tracker.py list

# Show the total monthly expense
python tracker.py total

# Remove a subscription you no longer need
python tracker.py remove --name Netflix
```

**Typical workflow**

```bash
# 1️⃣ Add each service as you subscribe
python tracker.py add --name AdobeCC --cost 52.99 --day 5
python tracker.py add --name Dropbox --cost 12.99 --day 12

# 2️⃣ Review the list whenever you like
python tracker.py list

# 3️⃣ Check the monthly total before budgeting
python tracker.py total

# 4️⃣ Clean up when you cancel a service
python tracker.py remove --name Dropbox
```

---

## Requirements  

| Dependency | Why it’s needed |
|------------|-----------------|
| Python 3.7+| Core language |
| `requests` (optional) | To send webhook notifications when `SUBS_TRACKER_WEBHOOK` is defined. If it’s not installed, the script will still work – it just skips the POST. |

Install the optional library if you plan to use webhooks:

```bash
pip install requests
```

No external database or services are required; everything lives in a single JSON file.

---

## Ideas to extend  

* **Monthly reminder** – Schedule a cron job (`0 9 1 * *`) that runs `python tracker.py total` and emails or pushes a notification.  
* **Upcoming charges view** – Add a `due-soon` command that lists subscriptions whose billing day is within the next N days.  
* **Currency support** – Store a `currency` field per entry or globally and format output accordingly.  
* **Export / import** – Implement `export` to CSV/Excel and `import` to bulk‑load from other tools.  
* **GUI / TUI** – Wrap the logic in a tiny web UI (Flask) or a terminal UI (curses/urwid) for non‑technical users.  
* **Multiple profiles** – Allow separate JSON files for “personal”, “family”, or “business” subscription sets.  
* **Integration with budgeting apps** – Add optional exporters for YNAB, Money‑Forward, etc., via their APIs.  

Feel free to fork the repo, add features, and share your improvements!
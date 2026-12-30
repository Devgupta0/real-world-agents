#!/usr/bin/env python3
"""
Monthly Subscription Expense Tracker

A tiny CLI tool to keep track of recurring subscription services.
It stores data locally in JSON (default: ~/.monthly_subscriptions.json)
and can optionally push updates to a webhook (URL taken from the
ENV variable SUBS_TRACKER_WEBHOOK).

Usage examples:
  python tracker.py add --name Netflix --cost 15.99 --day 15
  python tracker.py list
  python tracker.py total
  python tracker.py remove --name Netflix
  python tracker.py add --dry-run --name Spotify --cost 9.99 --day 1
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    import requests  # optional, used only if webhook is configured
except ImportError:
    requests = None


DATA_PATH = Path.home() / ".monthly_subscriptions.json"
WEBHOOK_URL = os.getenv("SUBS_TRACKER_WEBHOOK")


def load_data():
    if not DATA_PATH.exists():
        return {}
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        sys.exit(f"Error: Corrupted data file at {DATA_PATH}. Move or delete it.")


def save_data(data, dry_run=False):
    if dry_run:
        print("[DRY RUN] Would write the following data to", DATA_PATH)
        print(json.dumps(data, indent=2))
        return
    tmp_path = DATA_PATH.with_suffix(".tmp")
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        tmp_path.replace(DATA_PATH)
    except OSError as e:
        sys.exit(f"Failed to write data file: {e}")


def push_webhook(action, payload):
    if not WEBHOOK_URL:
        return
    if not requests:
        print("Warning: 'requests' library not installed – cannot post to webhook.")
        return
    try:
        resp = requests.post(WEBHOOK_URL, json={"action": action, "payload": payload}, timeout=5)
        resp.raise_for_status()
    except Exception as e:
        print(f"Webhook error ({action}): {e}")


def cmd_add(args):
    data = load_data()
    name = args.name.strip()
    if name in data:
        sys.exit(f"Error: Subscription '{name}' already exists.")
    try:
        cost = float(args.cost)
        if cost < 0:
            raise ValueError
    except ValueError:
        sys.exit("Error: --cost must be a non‑negative number.")
    try:
        day = int(args.day)
        if not (1 <= day <= 31):
            raise ValueError
    except ValueError:
        sys.exit("Error: --day must be an integer between 1 and 31.")

    entry = {"cost": round(cost, 2), "day": day, "added": datetime.utcnow().isoformat() + "Z"}
    data[name] = entry
    save_data(data, dry_run=args.dry_run)
    print(f"Added subscription '{name}': ${entry['cost']} on day {day}.")
    if not args.dry_run:
        push_webhook("add", {"name": name, "entry": entry})


def cmd_remove(args):
    data = load_data()
    name = args.name.strip()
    if name not in data:
        sys.exit(f"Error: Subscription '{name}' not found.")
    entry = data.pop(name)
    save_data(data, dry_run=args.dry_run)
    print(f"Removed subscription '{name}'.")
    if not args.dry_run:
        push_webhook("remove", {"name": name, "entry": entry})


def cmd_list(_args):
    data = load_data()
    if not data:
        print("No subscriptions recorded.")
        return
    print(f"{'Name':30} {'Cost':>8} {'Day':>4}")
    print("-" * 45)
    for name, info in sorted(data.items()):
        print(f"{name:30} ${info['cost']:>7.2f} {info['day']:>4}")


def cmd_total(_args):
    data = load_data()
    total = sum(info["cost"] for info in data.values())
    print(f"Monthly subscription total: ${total:.2f}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Track recurring subscription expenses.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without modifying data.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a new subscription.")
    add.add_argument("--name", required=True, help="Unique name of the service.")
    add.add_argument("--cost", required=True, help="Monthly cost (e.g., 9.99).")
    add.add_argument(
        "--day",
        required=True,
        help="Billing day of month (1‑31).",
    )
    add.set_defaults(func=cmd_add)

    rm = sub.add_parser("remove", help="Remove an existing subscription.")
    rm.add_argument("--name", required=True, help="Name of the service to delete.")
    rm.set_defaults(func=cmd_remove)

    lst = sub.add_parser("list", help="List all tracked subscriptions.")
    lst.set_defaults(func=cmd_list)

    tot = sub.add_parser("total", help="Show total monthly expense.")
    tot.set_defaults(func=cmd_total)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
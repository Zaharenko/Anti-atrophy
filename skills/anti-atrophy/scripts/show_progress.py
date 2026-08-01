#!/usr/bin/env python3
"""
Read the local progress log and print a plain-text summary.

Usage:
    python3 show_progress.py                 # full summary
    python3 show_progress.py --check-streak   # just checks for a mode-3 streak,
                                               # prints a one-line suggestion or nothing

No external dependencies. Reads ./anti-atrophy-log/log.jsonl.

Output is in English by default (this is a code-repo convention, not a
statement about who should read it) — the calling skill (see SKILL.md,
"Language" section) is responsible for translating this into the user's
actual language before presenting it to them.
"""

import argparse
import json
import os
from collections import Counter
from datetime import datetime, timedelta, timezone

LOG_FILE = os.path.join("anti-atrophy-log", "log.jsonl")

MODE_LABELS = {
    1: "Self + hints",
    2: "Incremental AI",
    3: "AI solved",
}

STREAK_THRESHOLD = 5  # consecutive mode-3 tasks before we suggest a check


def load_entries():
    if not os.path.exists(LOG_FILE):
        return []
    entries = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # skip corrupted lines rather than crashing
    return entries


def check_streak(entries):
    """Return a suggestion string if the last N tasks were all mode 3."""
    if len(entries) < STREAK_THRESHOLD:
        return None
    last_n = entries[-STREAK_THRESHOLD:]
    if all(e.get("mode") == 3 for e in last_n):
        return (f"Last {STREAK_THRESHOLD} tasks in a row were mode 3 "
                f"('AI solved') — consider trying one yourself.")
    return None


def print_summary(entries):
    if not entries:
        print("No data yet. The log appears after your first logged task.")
        return

    total = len(entries)
    mode_counts = Counter(e.get("mode") for e in entries)
    outcome_counts = Counter(e.get("outcome") for e in entries)
    total_tokens_saved = sum(e.get("est_tokens_saved", 0) or 0 for e in entries)

    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    recent = []
    for e in entries:
        try:
            ts = datetime.fromisoformat(e["timestamp"])
        except (KeyError, ValueError):
            continue
        if ts >= week_ago:
            recent.append(e)

    print("=" * 44)
    print("ANTI-ATROPHY — progress")
    print("=" * 44)
    print(f"Total tasks logged: {total}")
    print()
    print("By mode (all time):")
    for mode in (1, 2, 3):
        count = mode_counts.get(mode, 0)
        pct = (count / total * 100) if total else 0
        print(f"  {MODE_LABELS[mode]:<20} {count:>3}  ({pct:5.1f}%)")
    print()
    print(f"Last 7 days: {len(recent)} task(s)")
    if recent:
        recent_modes = Counter(e.get("mode") for e in recent)
        for mode in (1, 2, 3):
            count = recent_modes.get(mode, 0)
            print(f"  {MODE_LABELS[mode]:<20} {count:>3}")
    print()
    print("Outcomes:")
    for outcome, label in (("solved", "Solved"), ("partial", "Partial"),
                            ("gave-up", "Gave up / asked for the answer")):
        print(f"  {label:<32} {outcome_counts.get(outcome, 0)}")

    if total_tokens_saved > 0:
        print()
        print(f"~{total_tokens_saved} output tokens the AI didn't generate for you "
              f"(estimate, not a measurement — see SKILL.md)")

    streak_msg = check_streak(entries)
    if streak_msg:
        print()
        print(f"⚠ {streak_msg}")
    print("=" * 44)


def main():
    parser = argparse.ArgumentParser(description="Show anti-atrophy progress stats.")
    parser.add_argument("--check-streak", action="store_true",
                         help="Only check for a mode-3 streak, print suggestion or nothing")
    args = parser.parse_args()

    entries = load_entries()

    if args.check_streak:
        msg = check_streak(entries)
        if msg:
            print(msg)
        return

    print_summary(entries)


if __name__ == "__main__":
    main()

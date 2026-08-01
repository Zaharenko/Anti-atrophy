#!/usr/bin/env python3
"""
Append one coding-task record to the local progress log.

Usage:
    python3 log_progress.py --mode 3 --task "parse CSV rows" --outcome solved
    python3 log_progress.py --mode 1 --task "binary search" --outcome solved --est-tokens-saved 350

--est-tokens-saved is an OPTIONAL, ROUGH ESTIMATE (not a measurement) of how
many output tokens the AI likely avoided generating by not writing the full
implementation itself (relevant for modes 1 and 2 — mode 3 writes the full
thing, so savings are 0 by definition and the flag should be omitted or 0).
See SKILL.md for how this estimate is meant to be produced.

The log lives at ./anti-atrophy-log/log.jsonl relative to the current
working directory (i.e. wherever the coding agent is running), so it stays
with the project. It's plain JSON Lines — one JSON object per line — so it's
easy to inspect by hand or import into anything else later.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

LOG_DIR = "anti-atrophy-log"
LOG_FILE = os.path.join(LOG_DIR, "log.jsonl")

VALID_MODES = {"1", "2", "3"}
VALID_OUTCOMES = {"solved", "partial", "gave-up"}


def main():
    parser = argparse.ArgumentParser(description="Log an anti-atrophy coding task.")
    parser.add_argument("--mode", required=True, choices=sorted(VALID_MODES),
                         help="1=self+hints, 2=incremental AI drafting, 3=AI solved fully")
    parser.add_argument("--task", required=True, help="Short description of the task")
    parser.add_argument("--outcome", required=True, choices=sorted(VALID_OUTCOMES))
    parser.add_argument("--est-tokens-saved", type=int, default=0,
                         help="Rough estimate of output tokens avoided by not having "
                              "AI write the full solution (modes 1/2 only, default 0)")
    args = parser.parse_args()

    if args.est_tokens_saved < 0:
        print("error: --est-tokens-saved cannot be negative", file=sys.stderr)
        sys.exit(2)

    if int(args.mode) == 3 and args.est_tokens_saved != 0:
        print("warning: mode 3 is the AI writing everything — a nonzero "
              "--est-tokens-saved here doesn't make sense, logging as 0.",
              file=sys.stderr)
        args.est_tokens_saved = 0

    os.makedirs(LOG_DIR, exist_ok=True)

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": int(args.mode),
        "task": args.task.strip(),
        "outcome": args.outcome,
        "est_tokens_saved": args.est_tokens_saved,
    }

    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:
        print(f"Could not write to log file: {e}", file=sys.stderr)
        sys.exit(1)

    savings_note = f" (~{entry['est_tokens_saved']} tokens saved, estimate)" if entry['est_tokens_saved'] else ""
    print(f"Logged: mode={entry['mode']} outcome={entry['outcome']} task=\"{entry['task']}\"{savings_note}")


if __name__ == "__main__":
    main()

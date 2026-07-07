#!/usr/bin/env python3
"""
cli.py
------
Terminal "agent skill" for the Party Planner multi-agent system.
Lets you run the full guest -> menu -> shopping-list pipeline from the
command line, e.g. as part of a larger automation, a cron job, or an
Agents CLI-style skill invocation.

Usage:
    python cli.py --event "Sam's Birthday" --date "2026-08-15" \\
        --budget 200 \\
        --guest "Alice:vegan" --guest "Bob:none" --guest "Chris:gluten-free" \\
        --notes "Backyard party, casual"

Guests are passed as repeated --guest "Name:dietary_notes" flags.
"""

import argparse
import json
import sys

from agents.orchestrator import run_pipeline


def parse_guest_flag(value: str) -> dict:
    if ":" in value:
        name, notes = value.split(":", 1)
    else:
        name, notes = value, ""
    return {"name": name.strip(), "dietary_notes": notes.strip()}


def main():
    parser = argparse.ArgumentParser(description="Party Planner Agent CLI")
    parser.add_argument("--event", required=True, help="Event name")
    parser.add_argument("--date", required=True, help="Event date")
    parser.add_argument("--budget", required=True, type=float, help="Total budget")
    parser.add_argument("--notes", default="", help="Extra event notes")
    parser.add_argument(
        "--guest", action="append", required=True,
        help='Guest as "Name:dietary_notes" (repeatable)',
    )
    parser.add_argument("--json", action="store_true", help="Print raw JSON output")
    args = parser.parse_args()

    guests = [parse_guest_flag(g) for g in args.guest]

    try:
        result = run_pipeline(
            raw_guests=guests,
            event_name=args.event,
            event_date=args.date,
            budget=args.budget,
            event_notes=args.notes,
        )
    except ValueError as e:
        print(f"Input error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("\n=== INVITE AGENT ===\n")
    print(result["invite"])
    print("\n=== MENU AGENT ===\n")
    print(result["menu"])
    print("\n=== SHOPPING AGENT ===\n")
    print(result["shopping"])


if __name__ == "__main__":
    main()

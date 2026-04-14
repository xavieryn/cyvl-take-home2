#!/usr/bin/env python3
"""
AI Chief of Staff — Daily Brief
Fetches real Gmail + Google Calendar, triages with Claude, writes daily-notes/{date}.md

Usage:
    python main.py          # live Gmail + Google Calendar (default)
    python main.py --mock   # offline demo with realistic CYVL mock data

Setup (first time):
    python scripts/auth_google.py
"""

import sys
import argparse

import config
from agents.processing import ProcessingAgent
from agents.output import OutputAgent


def main() -> int:
    parser = argparse.ArgumentParser(description="CYVL AI Chief of Staff")
    parser.add_argument("--mock", action="store_true", help="Use mock data (offline demo only)")
    args = parser.parse_args()

    if not config.ANTHROPIC_API_KEY:
        print("Error: ANTHROPIC_API_KEY not set. Copy .env.example → .env and add your key.")
        return 1

    # --- Fetch data ---
    if args.mock:
        from scripts.mock_data import get_mock_data
        emails, events = get_mock_data()
        source = "mock"
    else:
        from agents.data_ingestion import DataIngestionAgent
        emails, events = DataIngestionAgent().run()
        source = "live"

    print(f"\nAI Chief of Staff — Daily Brief [{source}]")
    print(f"  Emails  : {len(emails)}")
    print(f"  Events  : {len(events)}")
    print(f"  Model   : {config.MODEL}")
    print()

    # --- Process ---
    briefing = ProcessingAgent().run(emails, events)

    # --- Output ---
    output_path = OutputAgent().run(briefing)

    print(f"\nBriefing → {output_path}")
    print(f"  Urgent items : {sum(1 for e in briefing.processed_emails if e.urgency.value == 'high')}")
    print(f"  Action items : {len(briefing.action_items)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
AI Chief of Staff — Daily Brief
Fetches real Gmail + Google Calendar, triages with Claude, writes daily-notes/{date}.md

Usage:
    python main.py

Setup (first time):
    python scripts/auth_google.py
"""

import sys

import config
from agents.processing import ProcessingAgent
from agents.output import OutputAgent


def main() -> int:
    if not config.ANTHROPIC_API_KEY:
        print("Error: ANTHROPIC_API_KEY not set. Copy .env.example → .env and add your key.")
        return 1

    from agents.data_ingestion import DataIngestionAgent
    from agents.notion_tasks import NotionTasksAgent

    emails, events = DataIngestionAgent().run()
    notion_tasks = NotionTasksAgent().run()

    print(f"\nAI Chief of Staff — Daily Brief [live]")
    print(f"  Emails : {len(emails)}")
    print(f"  Events : {len(events)}")
    print(f"  Tasks  : {len(notion_tasks)} open Notion tasks")
    print(f"  Model  : {config.MODEL}")
    print()

    briefing = ProcessingAgent().run(emails, events, notion_tasks)
    output_path = OutputAgent().run(briefing)

    from agents.gmail_triage import GmailTriageAgent
    triage_stats = GmailTriageAgent().run(briefing)

    print(f"\nBriefing → {output_path}")
    print(f"  Urgent  : {sum(1 for e in briefing.processed_emails if e.urgency.value == 'high')}")
    print(f"  Actions : {len(briefing.action_items)}")
    print(f"  Labeled : {triage_stats['labeled']} emails, {triage_stats['starred']} starred")
    return 0


if __name__ == "__main__":
    sys.exit(main())

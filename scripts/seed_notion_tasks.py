"""
Seed Notion with realistic CYVL CEO tasks across multiple days.
Some done, some open. Focused on Washington State contract + operations.

Usage:
    NOTION_TOKEN=secret_xxx NOTION_DATABASE_ID=xxx python scripts/seed_notion_tasks.py

To find your database ID:
    Open the database in Notion → copy URL → ID is the 32-char string after last /
    e.g. notion.so/cyvl/abc123...def456?v=... → ID is abc123...def456
"""

import os
import sys
from datetime import datetime, timedelta
import requests

NOTION_TOKEN = os.getenv("NOTION_TOKEN", "")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")
BASE_URL = "https://api.notion.com/v1"

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}

TODAY = datetime.now()

# Tasks: (title, status, priority, due_offset_days, category)
TASKS = [
    # --- 3 days ago (mostly done) ---
    ("Call WSDOT procurement lead re: contract scope", "Done", "High", -3, "Washington State"),
    ("Review WA State RFP requirements doc", "Done", "High", -3, "Washington State"),
    ("Confirm fleet availability for WA deployment (12 cars needed)", "Done", "High", -3, "Operations"),
    ("Sync with Reed on Series B term sheet", "Done", "Medium", -3, "Finance"),
    ("Send Nashville pilot follow-up to city contact", "Done", "Medium", -3, "City Contracts"),

    # --- 2 days ago (some done) ---
    ("Draft WA State proposal — timeline section", "Done", "High", -2, "Washington State"),
    ("Confirm LiDAR sensor capacity for state-scale deployment", "Done", "High", -2, "Operations"),
    ("Review Q1 board materials with Reed", "Done", "Medium", -2, "Finance"),
    ("Schedule legal review of WA contract terms", "In Progress", "High", -2, "Washington State"),
    ("Respond to Denver city intro inquiry (Alex Torres)", "Not Started", "Medium", -2, "City Contracts"),

    # --- Yesterday (mixed) ---
    ("Draft WA State proposal — pricing and limitations section", "In Progress", "High", -1, "Washington State"),
    ("Ensure 15-car fleet is serviced and GPS-calibrated for WA", "In Progress", "High", -1, "Operations"),
    ("Prep TechCrunch interview talking points", "Done", "Medium", -1, "PR"),
    ("Marcus Webb final CEO interview prep", "Done", "High", -1, "Hiring"),
    ("Align with Noah P on WA data pipeline architecture", "In Progress", "High", -1, "Washington State"),

    # --- Today ---
    ("Finalize WA State proposal draft for internal review", "Not Started", "High", 0, "Washington State"),
    ("Call WSDOT Marcus Webb — confirm April 21st meeting", "Not Started", "High", 0, "Washington State"),
    ("Verify WA deployment crew headcount (need 8 field operators)", "Not Started", "High", 0, "Operations"),
    ("Prepare Q1 board deck — executive summary section", "Not Started", "High", 0, "Finance"),
    ("Approve VP Engineering offer for Marcus Webb", "Not Started", "High", 0, "Hiring"),
    ("Review Nashville QA data discrepancy (Sector 4)", "Not Started", "Medium", 0, "City Contracts"),
    ("Weekly 1:1 with Noah Budris (VP Ops)", "Not Started", "Medium", 0, "Operations"),

    # --- Tomorrow ---
    ("Send WA proposal draft to legal for review", "Not Started", "High", 1, "Washington State"),
    ("Confirm WA State kickoff date — target May 5", "Not Started", "High", 1, "Washington State"),
    ("Check in with Brian D on Denver RFP status", "Not Started", "Medium", 1, "City Contracts"),
    ("TechCrunch interview with Rachel Ng", "Not Started", "Medium", 1, "PR"),

    # --- Later this week ---
    ("Submit final WA State contract proposal", "Not Started", "High", 5, "Washington State"),
    ("Board meeting — Q1 review + Series B discussion", "Not Started", "High", 5, "Finance"),
    ("Sequoia Q2 check-in — James Thornton", "Not Started", "High", 4, "Finance"),
    ("April All-Hands — CEO opening remarks", "Not Started", "Medium", 4, "Operations"),
]


def create_task(title: str, status: str, priority: str, due_offset: int, category: str):
    due_date = (TODAY + timedelta(days=due_offset)).strftime("%Y-%m-%d")
    payload = {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "Name": {
                "title": [{"text": {"content": title}}]
            },
            "Status": {
                "status": {"name": status}
            },
            "Priority": {
                "select": {"name": priority}
            },
            "Due Date": {
                "date": {"start": due_date}
            },
            "Category": {
                "select": {"name": category}
            },
        },
    }
    resp = requests.post(f"{BASE_URL}/pages", headers=HEADERS, json=payload)
    if resp.status_code == 200:
        print(f"  [OK] {title[:60]}")
    else:
        print(f"  [ERR] {title[:50]}: {resp.status_code} {resp.json().get('message', '')}")


def main():
    if not NOTION_TOKEN:
        print("Error: NOTION_TOKEN not set")
        sys.exit(1)
    if not DATABASE_ID:
        print("Error: NOTION_DATABASE_ID not set")
        sys.exit(1)

    # Verify token works
    resp = requests.get(f"{BASE_URL}/users/me", headers=HEADERS)
    if resp.status_code != 200:
        print(f"Error: Notion auth failed — {resp.json().get('message', '')}")
        sys.exit(1)
    print(f"Authed as: {resp.json().get('name', 'unknown')}")
    print(f"Seeding {len(TASKS)} tasks into database {DATABASE_ID}...\n")

    for task in TASKS:
        create_task(*task)

    print(f"\nDone. {len(TASKS)} tasks created.")
    print("Open your Notion database to see them.")


if __name__ == "__main__":
    main()

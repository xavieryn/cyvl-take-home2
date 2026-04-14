"""
Notion Tasks Agent
Fetches open tasks from CYVL Tasks database.
Returns Not Started + In Progress tasks sorted by due date + priority.
"""

import os
from typing import List
import requests

from models import NotionTask

BASE_URL = "https://api.notion.com/v1"


def _get_token() -> str:
    # settings.local.json is the source of truth (user updates it directly)
    import json
    from pathlib import Path
    local = Path(__file__).parent.parent / ".claude" / "settings.local.json"
    if local.exists():
        data = json.loads(local.read_text())
        headers_str = data.get("mcpServers", {}).get("notion", {}).get("env", {}).get("OPENAPI_MCP_HEADERS", "")
        if headers_str:
            headers_data = json.loads(headers_str)
            token = headers_data.get("Authorization", "").replace("Bearer ", "")
            if token:
                return token
    # Fallback to env
    return os.getenv("NOTION_TOKEN", "")


def _get_db_id() -> str:
    return os.getenv("NOTION_DATABASE_ID", "3421bf1a-c7f3-8102-9a0a-e86f72bc421b")


class NotionTasksAgent:
    """Fetches open Notion tasks from CYVL Tasks database."""

    def __init__(self):
        token = _get_token()
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": "2022-06-28",
            "Content-Type": "application/json",
        }
        self._db_id = _get_db_id()

    def run(self) -> List[NotionTask]:
        payload = {
            "filter": {
                "or": [
                    {"property": "Status", "status": {"equals": "Not Started"}},
                    {"property": "Status", "status": {"equals": "In Progress"}},
                ]
            },
            "sorts": [
                {"property": "Due Date", "direction": "ascending"},
                {"property": "Priority", "direction": "ascending"},
            ],
        }
        resp = requests.post(
            f"{BASE_URL}/databases/{self._db_id}/query",
            headers=self._headers,
            json=payload,
        )
        if resp.status_code != 200:
            print(f"[NotionTasks] Error {resp.status_code}: {resp.json().get('message','')}")
            return []

        tasks = []
        for item in resp.json().get("results", []):
            task = self._parse_task(item)
            if task:
                tasks.append(task)

        print(f"[NotionTasks] {len(tasks)} open tasks fetched")
        return tasks

    def _parse_task(self, item: dict) -> NotionTask | None:
        try:
            props = item["properties"]
            title_parts = props.get("Name", {}).get("title", [])
            title = "".join(p.get("plain_text", "") for p in title_parts) or "(untitled)"
            status = props.get("Status", {}).get("status", {}).get("name", "Not Started")
            priority = props.get("Priority", {}).get("select", {}) or {}
            priority_name = priority.get("name", "Medium")
            due = props.get("Due Date", {}).get("date", {}) or {}
            due_date = due.get("start")
            category = (props.get("Category", {}).get("select", {}) or {}).get("name", "")
            return NotionTask(
                id=item["id"],
                title=title,
                status=status,
                priority=priority_name,
                due_date=due_date,
                category=category,
            )
        except Exception as e:
            print(f"[NotionTasks] Could not parse task: {e}")
            return None

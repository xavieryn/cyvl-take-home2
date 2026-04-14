"""
Processing Agent — intelligence layer.
Triages emails, extracts action items, drafts replies, produces DailyBriefing.
Uses Claude with adaptive thinking (Anthropic SDK only — no fallbacks).
"""

import json
from datetime import datetime
from typing import Any, Dict, List

import anthropic

from models import (
    ActionItem, CalendarEvent, DailyBriefing,
    Email, EmailCategory, NotionTask, ProcessedEmail, Urgency,
)
import config

# Map non-standard category strings the model may produce → valid EmailCategory
_CATEGORY_MAP = {
    "updates": "fyi", "update": "fyi", "transactional": "fyi",
    "finance": "fyi", "social": "fyi", "work": "action_required",
    "promo": "newsletter", "promotional": "newsletter", "marketing": "newsletter",
    "personal": "fyi", "spam": "newsletter",
}

_TOOLS = [
    {
        "name": "save_email_analysis",
        "description": (
            "Save triage results for all emails at once. "
            "Call once with the full list — not per-email."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "processed_emails": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "email_id": {"type": "string"},
                            "subject": {"type": "string"},
                            "sender": {"type": "string"},
                            "urgency": {"type": "string", "enum": ["high", "medium", "low"]},
                            "category": {"type": "string", "enum": ["action_required", "meeting_request", "fyi", "newsletter", "other"]},
                            "action_items": {"type": "array", "items": {"type": "string"}},
                            "draft_reply": {"type": "string"},
                            "summary": {"type": "string"},
                        },
                        "required": ["email_id", "urgency", "category"],
                    },
                }
            },
            "required": ["processed_emails"],
        },
    },
    {
        "name": "save_action_items",
        "description": (
            "Save all action items from emails AND calendar events. "
            "Include meeting prep tasks."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "action_items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string"},
                            "description": {"type": "string"},
                            "source_type": {"type": "string", "enum": ["email", "calendar"]},
                            "source_id": {"type": "string"},
                            "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                            "due_date": {"type": "string"},
                        },
                        "required": ["title", "description", "source_type", "source_id", "priority"],
                    },
                }
            },
            "required": ["action_items"],
        },
    },
    {
        "name": "save_executive_summary",
        "description": (
            "Save the executive summary. 2-3 crisp paragraphs: "
            "what needs attention NOW, what requires prep, decisions pending."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"summary": {"type": "string"}},
            "required": ["summary"],
        },
    },
]


class ProcessingAgent:
    """Analyzes raw emails and events → DailyBriefing."""

    def __init__(self):
        self._processed_emails: List[ProcessedEmail] = []
        self._action_items: List[ActionItem] = []
        self._summary: str = ""

    def run(self, emails: List[Email], events: List[CalendarEvent], notion_tasks: List[NotionTask] = None) -> DailyBriefing:
        notion_tasks = notion_tasks or []
        print(f"[ProcessingAgent] Analyzing {len(emails)} emails, {len(events)} events, {len(notion_tasks)} notion tasks...")
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        messages = [{"role": "user", "content": self._build_prompt(emails, events, notion_tasks)}]

        while True:
            response = client.messages.create(
                model=config.MODEL,
                max_tokens=config.MAX_TOKENS,
                tools=_TOOLS,
                messages=messages,
            )

            if response.stop_reason == "end_turn":
                break

            if response.stop_reason == "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = self._execute_tool(block.name, block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result),
                        })
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})

        today = datetime.now().strftime("%Y-%m-%d")
        print(
            f"[ProcessingAgent] Done — {len(self._processed_emails)} emails processed, "
            f"{len(self._action_items)} action items"
        )
        return DailyBriefing(
            date=today,
            processed_emails=self._processed_emails,
            upcoming_events=events,
            action_items=self._action_items,
            notion_tasks=notion_tasks,
            executive_summary=self._summary,
        )

    def _build_prompt(self, emails: List[Email], events: List[CalendarEvent], notion_tasks: List[NotionTask] = None) -> str:
        today = datetime.now().strftime("%Y-%m-%d")
        emails_payload = [
            {
                "id": e.id,
                "subject": e.subject,
                "sender": f"{e.sender} <{e.sender_email}>",
                "body": e.body[:400] + ("…" if len(e.body) > 400 else ""),
                "timestamp": e.timestamp.isoformat(),
            }
            for e in emails
        ]
        events_payload = [
            {
                "id": ev.id,
                "title": ev.title,
                "start": ev.start.isoformat(),
                "end": ev.end.isoformat(),
                "attendees": ev.attendees,
                "description": ev.description,
            }
            for ev in events
        ]
        notion_payload = [
            {
                "title": t.title,
                "status": t.status,
                "priority": t.priority,
                "due_date": t.due_date,
                "category": t.category,
            }
            for t in (notion_tasks or [])
        ]

        return (
            f"You are the AI Chief of Staff for Daniel Pelaez, CEO of CYVL. Today is {today}.\n"
            f"CYVL builds an Infrastructure Intelligence Platform for government agencies.\n"
            f"Top priority: close the Washington State contract (proposal due end of April).\n\n"
            f"EMAILS TO TRIAGE:\n{json.dumps(emails_payload, indent=2)}\n\n"
            f"UPCOMING CALENDAR EVENTS:\n{json.dumps(events_payload, indent=2)}\n\n"
            f"OPEN NOTION TASKS:\n{json.dumps(notion_payload, indent=2)}\n\n"
            "Instructions:\n"
            "1. Call save_email_analysis — triage every email. "
            "Draft replies for action_required and meeting_request emails.\n"
            "2. Call save_action_items — extract action items from emails, calendar events, AND "
            "any overdue or high-priority Notion tasks. Flag Washington State items as high priority.\n"
            "3. Call save_executive_summary — 2-3 paragraphs covering: "
            "urgent emails, what meetings need prep, and which Notion tasks are most critical today."
        )

    def _execute_tool(self, name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        if name == "save_email_analysis":
            saved = 0
            for item in input_data.get("processed_emails", []):
                try:
                    raw_cat = item["category"].lower()
                    cat = _CATEGORY_MAP.get(raw_cat, raw_cat)
                    try:
                        email_cat = EmailCategory(cat)
                    except ValueError:
                        email_cat = EmailCategory.OTHER
                    self._processed_emails.append(ProcessedEmail(
                        email_id=item["email_id"],
                        subject=item.get("subject", "(no subject)"),
                        sender=item.get("sender", "Unknown"),
                        urgency=Urgency(item["urgency"].lower()),
                        category=email_cat,
                        action_items=item.get("action_items", []),
                        draft_reply=item.get("draft_reply"),
                        summary=item.get("summary", ""),
                    ))
                    saved += 1
                except Exception as e:
                    print(f"[ProcessingAgent] Skipping email {item.get('email_id')}: {e}")
            return {"saved": saved}

        if name == "save_action_items":
            saved = 0
            for item in input_data.get("action_items", []):
                try:
                    self._action_items.append(ActionItem(
                        title=item["title"],
                        description=item["description"],
                        source_type=item["source_type"].lower(),
                        source_id=item["source_id"],
                        priority=Urgency(item["priority"].lower()),
                        due_date=item.get("due_date"),
                    ))
                    saved += 1
                except Exception as e:
                    print(f"[ProcessingAgent] Skipping action item '{item.get('title')}': {e}")
            return {"saved": saved}

        if name == "save_executive_summary":
            self._summary = input_data.get("summary", "")
            return {"saved": True}

        return {"error": f"Unknown tool: {name}"}

"""
Output Agent
Renders DailyBriefing → clean Markdown file in daily-notes/.
No emoji, no Obsidian dependencies. Semantic frontmatter only.
"""

import re
from datetime import datetime
from pathlib import Path
from typing import List

from models import ActionItem, CalendarEvent, DailyBriefing, NotionTask, ProcessedEmail, Urgency
import config


class OutputAgent:
    """Writes daily briefing to daily-notes/{date}.md"""

    def run(self, briefing: DailyBriefing) -> str:
        output_dir = config.OUTPUT_PATH
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"{briefing.date}.md"
        path.write_text(self._render(briefing), encoding="utf-8")
        print(f"[OutputAgent] Written to {path}")
        return str(path)

    def _render(self, b: DailyBriefing) -> str:
        urgent = [e for e in b.processed_emails if e.urgency == Urgency.HIGH]
        medium = [e for e in b.processed_emails if e.urgency == Urgency.MEDIUM]
        low    = [e for e in b.processed_emails if e.urgency == Urgency.LOW]

        lines = [
            "---",
            f"date: {b.date}",
            "type: daily-briefing",
            f"emails_processed: {len(b.processed_emails)}",
            f"action_items: {len(b.action_items)}",
            f"urgent: {len(urgent)}",
            "---",
            "",
            f"# Daily Briefing — {b.date}",
            "",
            "## Executive Summary",
            "",
            b.executive_summary or "_No summary generated._",
            "",
            "---",
            "",
            "## Email Triage",
            "",
            f"**{len(urgent)} urgent · {len(medium)} medium · {len(low)} low**",
            "",
        ]

        if urgent:
            lines += ["### [URGENT]"]
            for e in urgent:
                lines += self._render_email(e)

        if medium:
            lines += ["", "### [MEDIUM]"]
            for e in medium:
                lines += self._render_email(e)

        if low:
            lines += ["", "### [LOW / FYI]"]
            for e in low:
                lines += self._render_email(e, compact=True)

        lines += ["", "---", "", "## Today's Schedule", ""]
        if b.upcoming_events:
            for ev in b.upcoming_events:
                lines += self._render_event(ev)
        else:
            lines.append("_No upcoming events._")

        # Notion tasks section
        if b.notion_tasks:
            in_progress = [t for t in b.notion_tasks if t.status == "In Progress"]
            not_started = [t for t in b.notion_tasks if t.status == "Not Started"]
            lines += ["", "---", "", "## Notion Tasks", ""]
            if in_progress:
                lines += ["### In Progress"]
                for t in in_progress:
                    due = f" · due {t.due_date}" if t.due_date else ""
                    lines.append(f"- [ ] [{t.priority.upper()}] **{t.title}**{due} `{t.category}`")
            if not_started:
                lines += ["", "### Not Started"]
                for t in not_started:
                    due = f" · due {t.due_date}" if t.due_date else ""
                    lines.append(f"- [ ] [{t.priority.upper()}] **{t.title}**{due} `{t.category}`")

        lines += ["", "---", "", "## Action Items", ""]
        if b.action_items:
            high_items = [i for i in b.action_items if i.priority == Urgency.HIGH]
            other_items = [i for i in b.action_items if i.priority != Urgency.HIGH]
            for item in high_items + other_items:
                due = f" · due {item.due_date}" if item.due_date else ""
                lines.append(f"- [ ] [{item.priority.value.upper()}] **{item.title}**{due}")
                lines.append(f"  {item.description}")
        else:
            lines.append("_No action items._")

        lines += [
            "",
            "---",
            f"_Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} · CYVL AI Chief of Staff_",
        ]
        return "\n".join(lines)

    def _render_email(self, e: ProcessedEmail, compact: bool = False) -> List[str]:
        lines = [
            "",
            f"#### {e.subject}",
            f"**From:** {e.sender} · **Category:** {e.category.value.replace('_', ' ').title()}",
            "",
            e.summary,
        ]
        if not compact and e.action_items:
            lines += ["", "**Action items:**"]
            lines += [f"- {a}" for a in e.action_items]
        if not compact and e.draft_reply:
            lines += [
                "",
                "<details>",
                "<summary>Draft Reply</summary>",
                "",
                "```",
                e.draft_reply,
                "```",
                "",
                "</details>",
            ]
        return lines

    def _render_event(self, ev: CalendarEvent) -> List[str]:
        start = ev.start.strftime("%I:%M %p")
        end = ev.end.strftime("%I:%M %p")
        lines = [f"- **{start}–{end}** {ev.title}"]
        if ev.attendees:
            shown = ev.attendees[:3]
            extra = f" +{len(ev.attendees) - 3}" if len(ev.attendees) > 3 else ""
            lines.append(f"  Attendees: {', '.join(shown)}{extra}")
        if ev.location:
            lines.append(f"  Location: {ev.location}")
        return lines

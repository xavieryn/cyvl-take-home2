"""
Email Drafter Agent
Uses Claude to draft replies in Daniel Pelaez's voice.
Presents draft for approval — does NOT send automatically.
"""

import anthropic
import config

DANIEL_CONTEXT = """
You are drafting an email reply on behalf of Daniel Pelaez, CEO of CYVL.

Daniel's tone for external professional contacts:
- Concise and direct. No filler phrases.
- Professional but not stiff. Confident.
- Short sentences. Get to the point in the first line.
- Sign off as: Daniel

CYVL context:
- Infrastructure Intelligence Platform for governments
- Top priority: Washington State contract (proposal due end of April 2026)
- Daniel's schedule: mornings reserved for deep work, meetings 1-4pm EST
"""


class EmailDrafterAgent:
    """Drafts email replies using Claude in Daniel's voice."""

    def __init__(self):
        self._client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def draft_reply(
        self,
        original_subject: str,
        original_from: str,
        original_body: str,
        instructions: str = "",
    ) -> str:
        """
        Draft a reply to an email.
        instructions: optional extra context (e.g. 'mention calendar invite sent for Apr 21 1pm')
        Returns the draft as a plain string (subject + body).
        """
        prompt = (
            f"{DANIEL_CONTEXT}\n\n"
            f"ORIGINAL EMAIL:\n"
            f"From: {original_from}\n"
            f"Subject: {original_subject}\n"
            f"Body:\n{original_body}\n\n"
            f"INSTRUCTIONS: {instructions}\n\n"
            "Draft a reply. Output ONLY the email body — no subject line, no metadata. "
            "End with a single line: 'Daniel'"
        )

        response = self._client.messages.create(
            model=config.MODEL,
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )

        return response.content[0].text.strip()

    def draft_with_calendar_context(
        self,
        original_subject: str,
        original_from: str,
        original_body: str,
        event_title: str,
        event_date: str,
        event_time: str,
    ) -> str:
        """Convenience wrapper when a calendar invite has already been sent."""
        instructions = (
            f"A calendar invite has already been sent for: {event_title} "
            f"on {event_date} at {event_time} EST (2 hours). "
            "Mention this in the reply. Keep it to 2-3 sentences max."
        )
        return self.draft_reply(
            original_subject=original_subject,
            original_from=original_from,
            original_body=original_body,
            instructions=instructions,
        )

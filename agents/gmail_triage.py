"""
Gmail Triage Agent
Applies labels and stars to emails in Gmail based on ProcessingAgent output.
Runs after ProcessingAgent — no AI needed, pure Gmail API writes.

Labels created (under CYVL/):
  CYVL/Urgent          → high urgency
  CYVL/Action Required → action_required category
  CYVL/Meeting Request → meeting_request category
  CYVL/FYI             → fyi category
  CYVL/Newsletter      → newsletter category

Stars:
  High urgency → starred (important_unread)
"""

from pathlib import Path
from typing import Dict, List

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from models import DailyBriefing, EmailCategory, Urgency

TOKEN_PATH = Path(__file__).parent.parent / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

# Gmail label names → what we create under CYVL/
_LABEL_NAMES = [
    "CYVL/Urgent",
    "CYVL/Action Required",
    "CYVL/Meeting Request",
    "CYVL/FYI",
    "CYVL/Newsletter",
]

_CATEGORY_TO_LABEL = {
    EmailCategory.ACTION_REQUIRED: "CYVL/Action Required",
    EmailCategory.MEETING_REQUEST: "CYVL/Meeting Request",
    EmailCategory.FYI:             "CYVL/FYI",
    EmailCategory.NEWSLETTER:      "CYVL/Newsletter",
    EmailCategory.OTHER:           None,
}


def _get_credentials() -> Credentials:
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json())
    return creds


class GmailTriageAgent:
    """Applies CYVL labels and stars to triaged emails in Gmail."""

    def __init__(self):
        self._creds = _get_credentials()
        self._service = build("gmail", "v1", credentials=self._creds)
        self._label_map: Dict[str, str] = {}  # name → id

    def run(self, briefing: DailyBriefing) -> Dict[str, int]:
        print(f"[GmailTriage] Applying labels to {len(briefing.processed_emails)} emails...")
        self._ensure_labels()
        starred = labeled = 0

        for email in briefing.processed_emails:
            add_labels = []
            remove_labels = []

            # Urgency → star + CYVL/Urgent label
            if email.urgency == Urgency.HIGH:
                add_labels.append("STARRED")
                if "CYVL/Urgent" in self._label_map:
                    add_labels.append(self._label_map["CYVL/Urgent"])
                starred += 1

            # Category → CYVL label
            cat_label = _CATEGORY_TO_LABEL.get(email.category)
            if cat_label and cat_label in self._label_map:
                add_labels.append(self._label_map[cat_label])

            if add_labels:
                try:
                    self._service.users().messages().modify(
                        userId="me",
                        id=email.email_id,
                        body={
                            "addLabelIds": add_labels,
                            "removeLabelIds": remove_labels,
                        },
                    ).execute()
                    labeled += 1
                except Exception as e:
                    print(f"[GmailTriage] Could not label {email.email_id}: {e}")

        print(f"[GmailTriage] Done — {labeled} labeled, {starred} starred")
        return {"labeled": labeled, "starred": starred}

    def _ensure_labels(self):
        """Create CYVL/* labels if they don't exist, build name→id map."""
        result = self._service.users().labels().list(userId="me").execute()
        existing = {l["name"]: l["id"] for l in result.get("labels", [])}

        for name in _LABEL_NAMES:
            if name in existing:
                self._label_map[name] = existing[name]
            else:
                try:
                    created = self._service.users().labels().create(
                        userId="me",
                        body={
                            "name": name,
                            "labelListVisibility": "labelShow",
                            "messageListVisibility": "show",
                            "color": {
                                "backgroundColor": "#4a86e8",
                                "textColor": "#ffffff",
                            },
                        },
                    ).execute()
                    self._label_map[name] = created["id"]
                    print(f"[GmailTriage] Created label: {name}")
                except Exception as e:
                    print(f"[GmailTriage] Could not create label '{name}': {e}")

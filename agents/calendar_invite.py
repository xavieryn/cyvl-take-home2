"""
Calendar Invite Agent
Creates Google Calendar events and sends invites to attendees.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Optional
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

TOKEN_PATH = Path(__file__).parent.parent / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

EST = ZoneInfo("America/New_York")


def _get_credentials() -> Credentials:
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_PATH.write_text(creds.to_json())
    return creds


class CalendarInviteAgent:
    """Creates Google Calendar events and sends invites."""

    def __init__(self):
        creds = _get_credentials()
        self._service = build("calendar", "v3", credentials=creds)

    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        attendees: List[str],
        description: str = "",
        location: str = "",
        add_meet: bool = True,
    ) -> dict:
        """
        Create a calendar event and send invites.
        start/end: timezone-aware datetimes (use EST = ZoneInfo('America/New_York'))
        attendees: list of email addresses
        add_meet: if True, auto-generates a Google Meet link
        Returns the created event dict (includes conferenceData.entryPoints for Meet link).
        """
        import uuid
        event_body = {
            "summary": title,
            "description": description,
            "location": location,
            "start": {
                "dateTime": start.isoformat(),
                "timeZone": "America/New_York",
            },
            "end": {
                "dateTime": end.isoformat(),
                "timeZone": "America/New_York",
            },
            "attendees": [{"email": email} for email in attendees],
            "reminders": {
                "useDefault": False,
                "overrides": [
                    {"method": "email", "minutes": 24 * 60},
                    {"method": "popup", "minutes": 15},
                ],
            },
            "guestsCanInviteOthers": False,
            "guestsCanSeeOtherGuests": True,
        }

        if add_meet:
            event_body["conferenceData"] = {
                "createRequest": {
                    "requestId": str(uuid.uuid4()),
                    "conferenceSolutionKey": {"type": "hangoutsMeet"},
                }
            }

        created = self._service.events().insert(
            calendarId="primary",
            body=event_body,
            sendUpdates="all",
            conferenceDataVersion=1 if add_meet else 0,
        ).execute()

        meet_link = ""
        for ep in created.get("conferenceData", {}).get("entryPoints", []):
            if ep.get("entryPointType") == "video":
                meet_link = ep.get("uri", "")
                break

        print(f"[CalendarInvite] Created: '{title}' → {created.get('htmlLink')}")
        if meet_link:
            print(f"[CalendarInvite] Meet link: {meet_link}")
        return created

    def patch_add_meet(self, event_id: str) -> dict:
        """Add Google Meet to an existing event."""
        import uuid
        patched = self._service.events().patch(
            calendarId="primary",
            eventId=event_id,
            body={
                "conferenceData": {
                    "createRequest": {
                        "requestId": str(uuid.uuid4()),
                        "conferenceSolutionKey": {"type": "hangoutsMeet"},
                    }
                }
            },
            conferenceDataVersion=1,
            sendUpdates="all",
        ).execute()

        meet_link = ""
        for ep in patched.get("conferenceData", {}).get("entryPoints", []):
            if ep.get("entryPointType") == "video":
                meet_link = ep.get("uri", "")
                break

        print(f"[CalendarInvite] Patched event with Meet: {meet_link}")
        return patched

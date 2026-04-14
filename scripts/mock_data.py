"""
Mock Data — realistic CYVL CEO inbox and calendar for demo/testing.
Run: python main.py (default, no --live flag needed)
"""

from datetime import datetime, timezone, timedelta
from typing import List, Tuple
from models import Email, CalendarEvent

_NOW = datetime.now(tz=timezone.utc)


def get_mock_emails() -> List[Email]:
    return [
        Email(
            id="email_001",
            subject="Washington State DOT — Contract Review Meeting Request",
            sender="Marcus Webb",
            sender_email="m.webb@wsdot.wa.gov",
            body=(
                "Hi Daniel,\n\n"
                "Following our call last week, we'd like to schedule a formal contract review meeting "
                "with our procurement team before the end of April. We need your proposal document "
                "covering project timeline, scope, pricing, and any limitations before we can move "
                "to signature. Can you confirm availability the week of April 21st?\n\n"
                "Best,\nMarcus Webb\nDirector of Infrastructure, WSDOT"
            ),
            timestamp=_NOW - timedelta(hours=3),
            labels=["INBOX", "IMPORTANT"],
        ),
        Email(
            id="email_002",
            subject="Series B Update — Board Deck Due Friday",
            sender="Reed Walker",
            sender_email="reed@cyvl.com",
            body=(
                "Daniel,\n\n"
                "Reminder that the Q1 board deck is due to me by Friday EOD so I can prep the financials "
                "section. Sequoia and Bessemer will be on the call. Key asks: ARR growth, city count, "
                "CAC/LTV update, and any state-level pipeline visibility you can share.\n\n"
                "Also — can you review the term sheet from Sequoia before Thursday? They want a signed "
                "LOI before end of month.\n\nReed"
            ),
            timestamp=_NOW - timedelta(hours=6),
            labels=["INBOX"],
        ),
        Email(
            id="email_003",
            subject="Re: Nashville Pilot — Data Quality Issue on Sector 4",
            sender="Brian Denenberg",
            sender_email="brian@cyvl.com",
            body=(
                "Daniel,\n\n"
                "Heads up — Nashville came back with a QA flag on the Sector 4 scan. They're seeing "
                "a ~12% discrepancy in pavement condition scores vs. their manual survey from 2023. "
                "Not a blocker for the contract renewal, but they want a written explanation before "
                "they sign off on the next phase. I've looped in Noah Parker to look at the model "
                "outputs. Wanted you aware in case they escalate.\n\nBrian"
            ),
            timestamp=_NOW - timedelta(hours=9),
            labels=["INBOX"],
        ),
        Email(
            id="email_004",
            subject="Intro: City of Denver — Infrastructure Director",
            sender="Alex Torres",
            sender_email="a.torres@denvergov.org",
            body=(
                "Hi Daniel,\n\n"
                "I was referred to you by our counterpart in Buffalo who spoke highly of CYVL's work "
                "there. Denver is currently RFP-ing for a city-wide infrastructure assessment covering "
                "roads, sidewalks, and drainage assets — about 6,200 lane miles. Would love to connect "
                "this week for a 20-min intro call.\n\nAlex Torres\nInfrastructure Director, City of Denver"
            ),
            timestamp=_NOW - timedelta(hours=14),
            labels=["INBOX"],
        ),
        Email(
            id="email_005",
            subject="Weekly Engineering Update — April 13",
            sender="Noah Parker",
            sender_email="noah.p@cyvl.com",
            body=(
                "Daniel,\n\n"
                "Quick weekly update:\n"
                "- LiDAR pipeline: 99.2% uptime this week across 8 active cities\n"
                "- AI model accuracy: 94.1% on pavement distress classification (up from 92.8%)\n"
                "- Washington State prep: I've allocated 2 engineers to the state-scale data pipeline\n"
                "- Hiring: VP Eng final interviews this week (3 candidates)\n\n"
                "Nothing blocking. Happy to jump on a call if needed.\n\nNoah"
            ),
            timestamp=_NOW - timedelta(hours=20),
            labels=["INBOX"],
        ),
        Email(
            id="email_006",
            subject="ASCE Infrastructure Report 2025 — Key Findings",
            sender="ASCE Newsletter",
            sender_email="newsletter@asce.org",
            body=(
                "The 2025 ASCE Infrastructure Report Card is out. National GPA: C+. "
                "Roads remain at D+ with an estimated $1.2T funding gap over 10 years. "
                "AI-assisted assessment tools are called out as a critical gap-closing strategy."
            ),
            timestamp=_NOW - timedelta(hours=26),
            labels=["INBOX"],
        ),
    ]


def get_mock_events() -> List[CalendarEvent]:
    today = _NOW.replace(hour=0, minute=0, second=0, microsecond=0)
    return [
        CalendarEvent(
            id="evt_001",
            title="Washington State DOT — Proposal Alignment Call",
            start=today + timedelta(hours=10),
            end=today + timedelta(hours=11),
            attendees=["m.webb@wsdot.wa.gov", "daniel@cyvl.com", "reed@cyvl.com"],
            description="Review draft proposal scope before formal submission.",
        ),
        CalendarEvent(
            id="evt_002",
            title="1:1 — Noah Parker (VP Engineering)",
            start=today + timedelta(hours=14),
            end=today + timedelta(hours=14, minutes=30),
            attendees=["noah.p@cyvl.com", "daniel@cyvl.com"],
            description="Weekly sync. This week: Washington State data pipeline, VP Eng hire.",
        ),
        CalendarEvent(
            id="evt_003",
            title="Board Prep Call — Q1 Board Meeting",
            start=today + timedelta(days=1, hours=9),
            end=today + timedelta(days=1, hours=10),
            attendees=["reed@cyvl.com", "daniel@cyvl.com", "margaret@sequoia.com"],
            description="Prep for Thursday board meeting. Reed presenting financials.",
        ),
        CalendarEvent(
            id="evt_004",
            title="Denver City Intro Call",
            start=today + timedelta(days=1, hours=15),
            end=today + timedelta(days=1, hours=15, minutes=30),
            attendees=["a.torres@denvergov.org", "brian@cyvl.com", "daniel@cyvl.com"],
            description="Intro call with Denver Infrastructure Director. 6,200 lane miles RFP.",
        ),
    ]


def get_mock_data() -> Tuple[List[Email], List[CalendarEvent]]:
    emails = get_mock_emails()
    events = get_mock_events()
    print(f"[MockData] {len(emails)} emails, {len(events)} events")
    return emails, events

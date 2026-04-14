# Skill: email-drafter

Trigger: "draft reply", "reply to", "respond to email", /email-drafter, "send a reply", "write back"

## What this does
Drafts email replies in Daniel's voice using Claude. If reply involves scheduling, creates a Google Calendar invite first, then references it in the reply.

## Meeting Scheduling Rules
- Preferred window: 1:00pm – 4:00pm EST — default to this
- If that doesn't work for the other party, offer morning slots; Daniel will adjust his schedule
- Do NOT imply he's unavailable outside 1–4pm — it's a preference, not a hard block
- For 2-hour meetings: 1–3pm or 2–4pm preferred
- Check calendar for conflicts before proposing a time
- Always set attendee invite emails (sendUpdates="all")

## Steps

### 1. Parse the email
Extract: sender email, subject, body, any scheduling request (duration, urgency, topic).

### 2. If scheduling involved
- Identify best open slot next week in 1–4pm window
- Use `CalendarInviteAgent` to create event and send invite
- Include attendee email, 2-line description, location (Zoom unless specified)

```python
from agents.calendar_invite import CalendarInviteAgent, EST
from datetime import datetime

agent = CalendarInviteAgent()
event = agent.create_event(
    title="...",
    start=datetime(YYYY, MM, DD, 13, 0, tzinfo=EST),
    end=datetime(YYYY, MM, DD, 15, 0, tzinfo=EST),
    attendees=["sender@email.com"],
    description="...",
    location="Zoom",
)
```

### 3. Draft the reply
Use `EmailDrafterAgent`:

```python
from agents.email_drafter import EmailDrafterAgent

agent = EmailDrafterAgent()
draft = agent.draft_with_calendar_context(
    original_subject="...",
    original_from="...",
    original_body="...",
    event_title="...",
    event_date="Monday, April 21",
    event_time="1:00pm–3:00pm",
)
print(draft)
```

Or for non-scheduling replies:
```python
draft = agent.draft_reply(
    original_subject="...",
    original_from="...",
    original_body="...",
    instructions="optional extra context",
)
```

### 4. Present draft to Daniel
Show the draft inline. Ask: "Send this? Or edit first?"

### 5. If approved — send via Gmail API
```python
from agents.data_ingestion import _get_credentials
from googleapiclient.discovery import build
import base64
from email.message import EmailMessage

creds = _get_credentials()
service = build('gmail', 'v1', credentials=creds)

msg = EmailMessage()
msg['To'] = 'recipient@email.com'
msg['Subject'] = 'Re: Original Subject'
msg.set_content(draft)

raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
service.users().messages().send(userId='me', body={'raw': raw}).execute()
```

## Tone rules (enforced in EmailDrafterAgent)
- Concise. First sentence = the point.
- No filler: no "Hope this finds you well", no "Please don't hesitate"
- Sign off: "Daniel"
- External contacts: professional, confident, not salesy

## Error handling
- No token.json: "Run `python scripts/auth_google.py`"
- Calendar conflict detected: surface alternatives before creating invite

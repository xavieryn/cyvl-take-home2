# Skill: daily-brief

Trigger: "today", /today, "daily brief", "morning brief", "what's on my plate", "start my day", /daily-brief

## What this does
Pulls real Gmail + Google Calendar → Claude triages → writes daily-notes/{date}.md → presents inline summary.

## Steps

1. Run: `python main.py`
   - Always live — real Gmail + Google Calendar
   - Needs token.json (one-time: `python scripts/auth_google.py`)

2. Read the output file: `daily-notes/{today}.md`

3. Present inline — short format:

```
## Daily Brief — {date}

### Executive Summary
{2-3 sentence version}

### Urgent ({N})
- [URGENT] {subject} — {one-line action needed}

### Today's Schedule
- {time} {event title}

### Action Items ({N} total)
- [ ] [HIGH] {title}
- [ ] [MEDIUM] {title}

Full brief: daily-notes/{date}.md
```

4. Ask: "Anything you want to act on now?"

## Priority rules
- Washington State contract items → always surface first, always HIGH
- Anything from WSDOT or state government → flag immediately
- Draft reply offers for action_required emails

## Error handling
- No token.json: "Run `python scripts/auth_google.py` to connect your Google account."
- No .env / no API key: "Copy .env.example → .env and add ANTHROPIC_API_KEY."
- API error: show error message exactly, don't retry silently

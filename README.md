# CYVL AI Chief of Staff

An AI-powered executive assistant for the CEO of CYVL. Connects to real Gmail, Google Calendar, and Notion — triages incoming data with Claude, writes a structured daily briefing, and applies labels directly in Gmail.

Built as a take-home for the CYVL AI Intern interview.

Resources Used: 
https://www.youtube.com/watch?v=mi4hcipESKQ&t=645s
https://github.com/JuliusBrussee/caveman/blob/main/README.md

---

## What It Does

Every morning, running `python main.py` does the following:

1. **Fetches real emails** from Gmail (primary inbox, last 24h, up to 10)
2. **Fetches real calendar events** from Google Calendar (next 2 days)
3. **Fetches open Notion tasks** from the CYVL Tasks database (Not Started + In Progress, sorted by due date)
4. **Triages everything with Claude** (Haiku 4.5 — cheapest/fastest) using a tool-use loop:
   - Classifies each email by urgency (high/medium/low) and category
   - Extracts action items from emails, calendar events, and overdue Notion tasks
   - Drafts replies for action-required emails
   - Writes a 2-3 paragraph executive summary prioritizing Washington State contract items
5. **Writes a daily briefing** to `daily-notes/YYYY-MM-DD.md` with structured sections
6. **Labels and stars emails in Gmail** under a `CYVL/*` label hierarchy (no AI needed — pure API writes)

On-demand (triggered via `/email-drafter` skill):

7. **Drafts email replies** in Daniel's voice using Claude — concise, no filler, signs as Daniel
8. **Creates Google Calendar events** with Google Meet links and sends invites to attendees

---

## Architecture

```
main.py
├── DataIngestionAgent      → Gmail API + Google Calendar API
├── NotionTasksAgent        → Notion API (database query)
├── ProcessingAgent         → Anthropic SDK (Claude Haiku, tool-use loop)
│   ├── save_email_analysis
│   ├── save_action_items
│   └── save_executive_summary
├── OutputAgent             → writes daily-notes/{date}.md
└── GmailTriageAgent        → applies CYVL/* labels + stars urgent emails

On-demand agents (triggered via /email-drafter skill):
├── EmailDrafterAgent       → Claude drafts replies in Daniel's voice
└── CalendarInviteAgent     → creates Google Calendar events with Google Meet
```

**Models** (`models.py`): Pydantic v2 — `Email`, `CalendarEvent`, `NotionTask`, `ProcessedEmail`, `ActionItem`, `DailyBriefing`. Strict type contracts between agents.

**Claude integration**: Manual tool-use loop (`while True` with `stop_reason == "tool_use"`). Three tools called in one pass. No streaming, no adaptive thinking (Haiku doesn't support it). Model: `claude-haiku-4-5-20251001` — $0.80/MTok in, $4.00/MTok out.

**Claude Code integration**: The repo doubles as a Claude Code workspace. `CLAUDE.md` + `context/` files give Claude persistent context about Daniel Pelaez (CEO), CYVL's business, team, and current priorities. `.claude/skills/daily-brief/SKILL.md` defines the `/today` trigger.

---

## Output Example

See [`daily-notes/2026-04-13.md`](daily-notes/2026-04-13.md) — a real output from a live run.

Sections:

- YAML frontmatter (emails processed, action item count, urgent count)
- Executive Summary (2-3 paragraphs, Washington State always surfaces first)
- Email Triage (URGENT / MEDIUM / LOW with draft replies in collapsible blocks)
- Today's Schedule (from Google Calendar)
- Notion Tasks (In Progress / Not Started with priority and due date)
- Action Items (sorted by priority, sourced from emails + calendar + Notion)

---

## Integrations

| Integration     | Method              | What It Does                            |
| --------------- | ------------------- | --------------------------------------- |
| Gmail           | Google API (OAuth2) | Fetch emails, apply labels, star urgent, send replies |
| Google Calendar | Google API (OAuth2) | Fetch events, create events with Google Meet          |
| Notion          | Notion API          | Query open tasks from CYVL Tasks DB                  |
| Claude          | Anthropic SDK       | Triage, summarize, draft replies                      |

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY
```

### 3. Google OAuth

```bash
python scripts/auth_google.py
```

Requires a `credentials.json` from Google Cloud Console with Gmail + Calendar scopes. Writes `token.json` on first run.

### 4. Notion

Create a Notion integration at [notion.so/my-integrations](https://www.notion.so/my-integrations).
Add `NOTION_TOKEN` to `.env`, or configure via `.claude/settings.local.json` if using the Notion MCP server.

Seed a demo task database:

```bash
python scripts/seed_notion_tasks.py
```

### 5. Run

```bash
python main.py
```

Output: `daily-notes/YYYY-MM-DD.md`

---

## Project Structure

```
.
├── main.py                         # Entry point — orchestrates all agents
├── models.py                       # Pydantic models (shared contracts)
├── config.py                       # Env vars, model selection, paths
├── agents/
│   ├── data_ingestion.py           # Gmail + Calendar fetch
│   ├── notion_tasks.py             # Notion task fetch
│   ├── processing.py               # Claude triage (tool-use loop)
│   ├── output.py                   # Markdown renderer
│   ├── gmail_triage.py             # Gmail label + star writer
│   ├── email_drafter.py            # Claude drafts replies in Daniel's voice
│   └── calendar_invite.py          # Creates calendar events with Google Meet
├── scripts/
│   ├── auth_google.py              # One-time Google OAuth setup
│   └── seed_notion_tasks.py        # Seed demo Notion database
├── daily-notes/                    # Generated briefings (output)
├── context/                        # Claude Code persistent context
│   ├── me.md                       # CEO profile
│   ├── work.md                     # CYVL business context
│   ├── team.md                     # Team structure
│   ├── current-priorities.md       # Active priorities (WA State contract)
│   └── goals.md                    # Q2 2026 goals
├── CLAUDE.md                       # Claude Code brain file
└── .claude/
    ├── rules/communication-style.md
    ├── skills/daily-brief/SKILL.md  # /today trigger definition
    └── skills/email-drafter/SKILL.md # /email-drafter trigger definition
```

---

## Design Decisions

**Why Haiku over Sonnet/Opus?** This runs every morning. Haiku is 5-6x cheaper and fast enough for structured triage. The tool-use schema does the heavy lifting — the model just needs to fill slots.

**Why no mock data?** The demo should reflect real usage. All data is live. The Notion seed script (`scripts/seed_notion_tasks.py`) creates realistic tasks if the database is empty.

**Why a tool-use loop instead of structured output?** Three separate extraction tasks (email analysis, action items, executive summary) with different schemas. Tools let Claude call them in any order and give structured feedback on each save. More reliable than a single large JSON response.

**Why Gmail labels as a separate agent?** Clean separation of concerns. `ProcessingAgent` only reads and thinks. `GmailTriageAgent` only writes. No AI needed for the write pass — just map urgency/category to label IDs.

**Why CLAUDE.md + context files?** The assistant gets smarter over time without re-explaining company context every session. `context/current-priorities.md` is the single file to update when priorities shift. Washington State contract always surfaces as top priority because it's in the prompt context.

---

## Main Lesson/Takeaways

It is very difficult to create a unique workflow without actually being the person who is going to use it. I had to make a lot of design assumptions in what Daniel would want. I did this based off of researching online what CEO's feel like is most repetitive/dislike doing. 

Keep everything as concise as possible. On the first project I made, I realized that this looked like a lot of fluff and seemed pretty on the outside, but useful to someone who wanted to use it everyday. I asked for a lot without being specific enough. This in part was because I was exploring it, but that is also why I think restarting and making this second project was a lot better. 

Start simple, then build up. Similar to the first part, in the first project, the first thing I did was send claude the pdf that I was given. Based off of this and scraping the website, it created a complicated structure of all types of relationships and all types of templates for engineers, designers, all the different types of meeting notes etc. However, none of it made sense to me, and a lot would go unused even if it was given to Daniel. So, when I started again, I made sure to go one step at a time and just add features that I would want as a CEO and made sure that it fully understood the purpose of this project, being his "AI Chief of Staff" (Executive Assistant) 

---

## What I'd Build Next

**Meeting notes** — capture meeting transcript → structured notes → action items → auto-create Notion tasks.

**Calendar optimizer** — detect scheduling conflicts, suggest fixes, block deep work time around key deadlines.

**Slack integration** — surface urgent Slack threads in the daily brief alongside email & notion.

**Continuous brief** — instead of one morning run, a lightweight daemon that re-triages new emails throughout the day and appends to the live brief.

**Prompt caching** — the system prompt + context files are the same every run. Cache the prefix to cut cost ~90% on the ProcessingAgent calls.

**Daniel Wiki** - Based off of Andrej Karpathy's recent post https://www.youtube.com/watch?v=sboNwYmH3AY&list=LL&index=4

**Remotion Linkedin** - Create engaging Linkedin videos with https://www.remotion.dev/ (personally interested in how this engages with Claude Code)

---

## Notes

- `token.json` is gitignored — contains OAuth credentials. Re-generate with `python scripts/auth_google.py`.
- `.claude/settings.local.json` is gitignored — contains Notion token.
- `CLAUDE.md` is the entry point for Claude Code context. Everything in `context/` is referenced from there.

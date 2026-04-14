import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Google OAuth paths
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
GOOGLE_TOKEN_PATH = os.getenv("GOOGLE_TOKEN_PATH", "token.json")

# Output folder (daily briefings written here)
OUTPUT_PATH = Path(os.getenv("OUTPUT_PATH", "daily-notes"))

# Pipeline config
MAX_EMAILS = int(os.getenv("MAX_EMAILS", "10"))
CALENDAR_DAYS_AHEAD = int(os.getenv("CALENDAR_DAYS_AHEAD", "2"))

# Model — Haiku 4.5: cheapest + fastest ($0.80/MTok in, $4.00/MTok out)
MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 8096

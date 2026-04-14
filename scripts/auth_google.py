"""
Google OAuth2 setup — run once to create token.json.
Opens browser, you approve, saves token.json in project root.

Usage:
    python scripts/auth_google.py
"""

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

CREDENTIALS_PATH = Path.home() / ".config" / "gws" / "client_secret.json"
TOKEN_PATH = Path("token.json")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def main():
    if not CREDENTIALS_PATH.exists():
        print(f"ERROR: client_secret.json not found at {CREDENTIALS_PATH}")
        return

    print("Opening browser for Google sign-in...")
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=True)
    TOKEN_PATH.write_text(creds.to_json())
    print(f"Saved token to {TOKEN_PATH}")
    print("Ready — run: python main.py --live")


if __name__ == "__main__":
    main()

"""Configuration management for email automation."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Gmail API settings
GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]
GMAIL_CLIENT_ID = os.getenv("GMAIL_CLIENT_ID")
GMAIL_CLIENT_SECRET = os.getenv("GMAIL_CLIENT_SECRET")
TOKEN_PATH = DATA_DIR / "token.json"
CREDENTIALS_PATH = BASE_DIR / "credentials.json"

# Anthropic API
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Email filtering
TARGET_SENDER = os.getenv("TARGET_SENDER", "hello@theinformation.com")
DIGEST_RECIPIENT = os.getenv("DIGEST_RECIPIENT")

# Scheduling
DIGEST_TIME = os.getenv("DIGEST_TIME", "18:00")
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "5"))

# Timezone
TIMEZONE = os.getenv("TIMEZONE", "America/Los_Angeles")

# Storage
EMAILS_DB_PATH = DATA_DIR / "emails.json"
PROCESSED_IDS_PATH = DATA_DIR / "processed_ids.json"


def validate_config():
    """Validate that all required configuration is present."""
    errors = []

    if not ANTHROPIC_API_KEY:
        errors.append("ANTHROPIC_API_KEY is not set")

    if not DIGEST_RECIPIENT:
        errors.append("DIGEST_RECIPIENT is not set")

    if not CREDENTIALS_PATH.exists():
        errors.append(
            f"Gmail credentials.json not found at {CREDENTIALS_PATH}. "
            "Download it from Google Cloud Console."
        )

    if errors:
        raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))

    return True

"""
Configuration — central settings for the Export Automation System.

All runtime parameters (keywords, source toggles, paths, limits)
are read from environment variables with sensible defaults so the
app can start without a .env file during development.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Gmail SMTP ───────────────────────────────────────────────────
GMAIL_EMAIL = os.getenv("GMAIL_EMAIL", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

# ── Gemini AI ────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── Search ───────────────────────────────────────────────────────
SEARCH_KEYWORD = os.getenv("SEARCH_KEYWORD", "Singing Bowls")
MAX_RESULTS_PER_SOURCE = int(os.getenv("MAX_RESULTS_PER_SOURCE", "20"))

ENABLED_SOURCES = [
    "Google",
    "Facebook",
    "LinkedIn",
    "Business Directories",
    "Company Websites",
]

# ── Outreach ─────────────────────────────────────────────────────
DAILY_SEND_LIMIT = int(os.getenv("DAILY_SEND_LIMIT", "100"))
SEND_DELAY_SECONDS = int(os.getenv("SEND_DELAY_SECONDS", "3"))
PRESENTATION_PATH = os.getenv(
    "PRESENTATION_PATH", "assets/company_presentation.pdf"
)

# ── Paths ────────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

BUYERS_CSV = os.path.join(DATA_DIR, "buyers.csv")
SENT_LOG_CSV = os.path.join(DATA_DIR, "sent_log.csv")
BUSINESS_EMAILS_CSV = os.path.join(DATA_DIR, "business_emails.csv")
INDIVIDUAL_EMAILS_CSV = os.path.join(DATA_DIR, "individual_emails.csv")
SETTINGS_JSON = os.path.join(DATA_DIR, "settings.json")

# ── CSV Schemas ──────────────────────────────────────────────────
BUYER_FIELDS = [
    "buyer_name",
    "company_name",
    "email",
    "website",
    "country",
    "source_platform",
    "discovered_at",
]

SENT_LOG_FIELDS = [
    "email",
    "status",
    "timestamp",
    "campaign_subject",
]

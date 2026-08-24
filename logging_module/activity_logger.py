"""
Activity Logger — single point of truth for all CSV / JSON I/O.

Every discovery event and outreach attempt flows through this module
so the rest of the codebase never touches the filesystem directly.
"""

import csv
import json
import os
from datetime import datetime, timezone

import config


def _ensure_file(path: str, fieldnames: list[str]) -> None:
    """Create the CSV with a header row if it doesn't exist yet."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=fieldnames).writeheader()


# ── Buyers ───────────────────────────────────────────────────────

def read_buyers() -> list[dict]:
    """Return every buyer record as a list of dicts."""
    _ensure_file(config.BUYERS_CSV, config.BUYER_FIELDS)
    with open(config.BUYERS_CSV, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def append_buyers(records: list[dict]) -> int:
    """Append new buyer records; returns the count actually written."""
    _ensure_file(config.BUYERS_CSV, config.BUYER_FIELDS)
    existing_emails = {b["email"].lower() for b in read_buyers()}
    written = 0
    with open(config.BUYERS_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=config.BUYER_FIELDS)
        for rec in records:
            if rec.get("email", "").lower() not in existing_emails:
                rec.setdefault("discovered_at", datetime.now(timezone.utc).isoformat())
                writer.writerow(rec)
                existing_emails.add(rec["email"].lower())
                written += 1
    return written


def buyer_count() -> int:
    return len(read_buyers())


# ── Sent Log ─────────────────────────────────────────────────────

def read_sent_log() -> list[dict]:
    _ensure_file(config.SENT_LOG_CSV, config.SENT_LOG_FIELDS)
    with open(config.SENT_LOG_CSV, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def already_sent_emails() -> set[str]:
    """Emails that have been sent at least once (regardless of status)."""
    return {
        row["email"].lower()
        for row in read_sent_log()
        if row.get("status") == "sent"
    }


def log_send(email: str, status: str, subject: str = "") -> None:
    _ensure_file(config.SENT_LOG_CSV, config.SENT_LOG_FIELDS)
    with open(config.SENT_LOG_CSV, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=config.SENT_LOG_FIELDS).writerow(
            {
                "email": email,
                "status": status,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "campaign_subject": subject,
            }
        )


# ── Classified Emails ────────────────────────────────────────────

def _read_email_list(path: str) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row["email"] for row in reader if row.get("email")]


def _write_email_list(path: str, emails: list[str]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["email"])
        writer.writeheader()
        for e in emails:
            writer.writerow({"email": e})


def read_business_emails() -> list[str]:
    return _read_email_list(config.BUSINESS_EMAILS_CSV)


def read_individual_emails() -> list[str]:
    return _read_email_list(config.INDIVIDUAL_EMAILS_CSV)


def write_classified_emails(
    business: list[str], individual: list[str]
) -> None:
    _write_email_list(config.BUSINESS_EMAILS_CSV, business)
    _write_email_list(config.INDIVIDUAL_EMAILS_CSV, individual)


# ── Settings ─────────────────────────────────────────────────────

_DEFAULT_SETTINGS = {
    "gmail_email": "",
    "gmail_app_password": "",
    "default_subject": "Premium Singing Bowls — Direct from Nepal",
    "default_body": (
        "Dear Buyer,\n\n"
        "We are a leading exporter of handcrafted Singing Bowls from Nepal. "
        "Please find our latest catalog attached.\n\n"
        "Looking forward to hearing from you.\n\n"
        "Warm regards,\nExport Team"
    ),
    "send_delay": 3,
    "daily_limit": 100,
    "gemini_api_key": "",
}


def load_settings() -> dict:
    if os.path.exists(config.SETTINGS_JSON):
        with open(config.SETTINGS_JSON, "r", encoding="utf-8") as f:
            saved = json.load(f)
            merged = {**_DEFAULT_SETTINGS, **saved}
            return merged
    # Bootstrap from env vars on first run
    return {
        **_DEFAULT_SETTINGS,
        "gmail_email": config.GMAIL_EMAIL,
        "gmail_app_password": config.GMAIL_APP_PASSWORD,
        "gemini_api_key": config.GEMINI_API_KEY,
    }


def save_settings(data: dict) -> None:
    os.makedirs(os.path.dirname(config.SETTINGS_JSON), exist_ok=True)
    with open(config.SETTINGS_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

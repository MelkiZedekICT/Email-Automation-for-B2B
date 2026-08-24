"""
Email Validator — regex-based validation with quality filters.

Filters out malformed, placeholder, or unreachable-looking addresses
before they are queued for outreach.
"""

import re

# RFC 5322 simplified pattern — good enough for business email validation
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)

_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"}

_DISPOSABLE_DOMAINS = {
    "mailinator.com",
    "guerrillamail.com",
    "tempmail.com",
    "throwaway.email",
    "yopmail.com",
    "sharklasers.com",
    "guerrillamailblock.com",
    "grr.la",
    "discard.email",
}

_PLACEHOLDER_PATTERNS = {
    "noreply",
    "no-reply",
    "donotreply",
    "do-not-reply",
    "example.com",
    "test.com",
    "localhost",
    "sentry.io",
}


def is_valid_email(email: str) -> bool:
    """
    Return True only if the address passes every quality gate:
    1. Matches the basic email regex
    2. Not an image-extension false positive
    3. Domain is not obviously disposable
    4. Local part is not a placeholder/noreply
    5. Domain length is reasonable (≤ 50 chars)
    """
    if not email or not isinstance(email, str):
        return False

    email = email.strip().lower()

    # Basic pattern
    if not _EMAIL_RE.match(email):
        return False

    local, domain = email.rsplit("@", 1)

    # Image extension false positive
    if any(email.endswith(ext) for ext in _IMAGE_EXTENSIONS):
        return False

    # Domain length guard
    if len(domain) > 50:
        return False

    # Disposable domain
    if domain in _DISPOSABLE_DOMAINS:
        return False

    # Placeholder / noreply
    if any(p in local or p in domain for p in _PLACEHOLDER_PATTERNS):
        return False

    return True


def extract_emails_from_text(text: str) -> list[str]:
    """Pull all email-shaped strings from raw text, deduplicated."""
    raw = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    seen = set()
    results = []
    for e in raw:
        e_lower = e.lower().strip()
        if e_lower not in seen and is_valid_email(e_lower):
            seen.add(e_lower)
            results.append(e_lower)
    return results


def validate_list(emails: list[str]) -> tuple[list[str], list[str]]:
    """Split a list into (valid, invalid) sublists."""
    valid, invalid = [], []
    for e in emails:
        (valid if is_valid_email(e) else invalid).append(e)
    return valid, invalid

"""
Email Classification Module

Provides functionality to classify email addresses into 'business' or 'individual'
categories using the Google Gemini API, with a heuristic rule-based fallback.
"""

import json
import re

try:
    import google.generativeai as genai
except ImportError:
    genai = None


# Rule-based classification fallback

_BUSINESS_INDICATORS = {
    "info@", "sales@", "contact@", "support@", "admin@",
    "office@", "hello@", "team@", "enquiry@", "inquiry@",
    "marketing@", "export@", "import@", "trade@", "order@",
    "purchase@", "wholesale@", "business@", "corp@", "company@",
}

_INDIVIDUAL_TLDS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "aol.com", "icloud.com", "mail.com", "protonmail.com",
    "yandex.com", "live.com", "msn.com",
}


def _heuristic_classify(email: str) -> str:
    """Rule-based fallback when Gemini is unavailable."""
    email = email.lower().strip()
    local = email.split("@")[0]
    domain = email.split("@")[1] if "@" in email else ""

    # Check business prefixes
    for prefix in _BUSINESS_INDICATORS:
        if email.startswith(prefix):
            return "business"

    # Personal email providers → individual
    if domain in _INDIVIDUAL_TLDS:
        return "individual"

    # Custom domain → likely business
    return "business"


# Generative AI classification

def classify_emails(
    emails: list[str], api_key: str = ""
) -> dict[str, str]:
    """
    Classify each email as 'business' or 'individual'.

    Returns a dict mapping email → label.
    Uses Gemini API if api_key is provided, otherwise falls back
    to the heuristic classifier.
    """
    if not emails:
        return {}

    # Deduplicate
    unique_emails = list(set(e.lower().strip() for e in emails if e))

    # Try Gemini AI first
    if api_key and genai is not None:
        try:
            return _gemini_classify(unique_emails, api_key)
        except Exception as e:
            print(f"[AI Classifier] Gemini API failed, using heuristic: {e}")

    # Fallback: heuristic
    return {e: _heuristic_classify(e) for e in unique_emails}


def _gemini_classify(emails: list[str], api_key: str) -> dict[str, str]:
    """Call Gemini API to classify emails in batches."""
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")

    results = {}
    batch_size = 30

    for i in range(0, len(emails), batch_size):
        batch = emails[i : i + batch_size]
        prompt = (
            "Classify each of the following email addresses as either "
            "'business' or 'individual'. A business email uses a company "
            "domain or generic prefix like info@, sales@, etc. An individual "
            "email uses a personal provider like gmail.com, yahoo.com, etc.\n\n"
            "Return ONLY a valid JSON object mapping each email to its label.\n"
            "Example: {\"info@company.com\": \"business\", \"john@gmail.com\": \"individual\"}\n\n"
            "Emails to classify:\n"
        )
        prompt += "\n".join(f"- {e}" for e in batch)

        response = model.generate_content(prompt)
        text = response.text.strip()

        # Extract JSON from response
        json_match = re.search(r"\{[^{}]+\}", text, re.DOTALL)
        if json_match:
            try:
                batch_results = json.loads(json_match.group())
                for email, label in batch_results.items():
                    label = label.lower().strip()
                    if label not in ("business", "individual"):
                        label = _heuristic_classify(email)
                    results[email.lower()] = label
            except json.JSONDecodeError:
                # Fall back for this batch
                for e in batch:
                    results[e] = _heuristic_classify(e)
        else:
            for e in batch:
                results[e] = _heuristic_classify(e)

    return results


def split_classified(
    classification: dict[str, str],
) -> tuple[list[str], list[str]]:
    """Split a classification dict into (business_list, individual_list)."""
    business = [e for e, label in classification.items() if label == "business"]
    individual = [e for e, label in classification.items() if label == "individual"]
    return business, individual

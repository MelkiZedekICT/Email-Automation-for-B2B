"""
Data Extractor — normalizes raw search results into the buyer schema.

Receives unstructured/semi-structured dicts from each search adapter
and outputs clean records conforming to config.BUYER_FIELDS.
"""

from datetime import datetime, timezone


def normalize_record(raw: dict, source_platform: str) -> dict:
    """
    Map a raw search-adapter result into the canonical buyer schema.

    Expected keys in *raw* (all optional):
        name, company, email, website, country

    Missing fields default to empty strings.
    """
    return {
        "buyer_name": (raw.get("name") or "").strip(),
        "company_name": (raw.get("company") or "").strip(),
        "email": (raw.get("email") or "").strip().lower(),
        "website": (raw.get("website") or "").strip(),
        "country": (raw.get("country") or "").strip(),
        "source_platform": source_platform,
        "discovered_at": datetime.now(timezone.utc).isoformat(),
    }


def normalize_bulk(raw_records: list[dict], source: str) -> list[dict]:
    """Normalize a batch of raw records, dropping those without email."""
    results = []
    for r in raw_records:
        normed = normalize_record(r, source)
        if normed["email"]:
            results.append(normed)
    return results

"""
Google Search Adapter — discovers buyer leads via Google search results.

Uses the requests + BeautifulSoup scraping approach to find
potential buyers matching the configured keyword.
"""

import re
import requests
from bs4 import BeautifulSoup
from validation.email_validator import extract_emails_from_text


_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def search(keyword: str, max_results: int = 20) -> list[dict]:
    """
    Query Google for '<keyword> buyers email contact' and extract
    buyer-shaped records from the result snippets and linked pages.

    Returns a list of raw dicts: {name, company, email, website, country}.
    """
    results = []
    queries = [
        f"{keyword} buyers email contact",
        f"{keyword} wholesale importers email",
        f"{keyword} distributors contact email",
    ]

    for query in queries:
        try:
            url = "https://www.google.com/search"
            params = {"q": query, "num": min(max_results, 10)}
            resp = requests.get(url, params=params, headers=_HEADERS, timeout=10)
            if resp.status_code != 200:
                print(f"Google returned status code {resp.status_code} for query: {query}")
                continue

            soup = BeautifulSoup(resp.text, "html.parser")

            # Extract links from search results
            for link_tag in soup.find_all("a", href=True):
                href = link_tag["href"]
                if "/url?q=" in href:
                    actual_url = href.split("/url?q=")[1].split("&")[0]
                    if actual_url.startswith("http"):
                        try:
                            page_resp = requests.get(
                                actual_url, headers=_HEADERS, timeout=8
                            )
                            if page_resp.status_code == 200:
                                emails = extract_emails_from_text(page_resp.text)
                                page_soup = BeautifulSoup(page_resp.text, "html.parser")
                                title = page_soup.title.string if page_soup.title else ""

                                for email in emails[:3]:
                                    results.append({
                                        "name": "",
                                        "company": title.strip()[:100] if title else "",
                                        "email": email,
                                        "website": actual_url,
                                        "country": _infer_country(actual_url, page_resp.text),
                                    })
                        except Exception:
                            continue

                if len(results) >= max_results:
                    break

        except Exception:
            continue

    return results[:max_results]


def _infer_country(url: str, text: str) -> str:
    """Best-effort country inference from URL TLD or page text."""
    tld_map = {
        ".uk": "United Kingdom", ".de": "Germany", ".fr": "France",
        ".in": "India", ".au": "Australia", ".ca": "Canada",
        ".jp": "Japan", ".cn": "China", ".kr": "South Korea",
        ".nl": "Netherlands", ".it": "Italy", ".es": "Spain",
        ".br": "Brazil", ".mx": "Mexico", ".nz": "New Zealand",
        ".com": "USA",
    }
    for tld, country in tld_map.items():
        if tld in url.lower():
            return country
    return ""

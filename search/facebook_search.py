"""
Facebook Search Adapter — discovers buyer leads from Facebook pages/groups.

Searches for public Facebook pages and groups related to the
keyword and extracts contact information where available.
"""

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
    Search Google for Facebook pages/groups matching the keyword
    and extract any publicly visible contact emails.
    """
    results = []
    query = f"site:facebook.com {keyword} buyer contact email"

    try:
        url = "https://www.google.com/search"
        params = {"q": query, "num": 10}
        resp = requests.get(url, params=params, headers=_HEADERS, timeout=10)
        if resp.status_code != 200:
            return results

        soup = BeautifulSoup(resp.text, "html.parser")

        for link_tag in soup.find_all("a", href=True):
            href = link_tag["href"]
            if "/url?q=" in href and "facebook.com" in href:
                actual_url = href.split("/url?q=")[1].split("&")[0]
                try:
                    page_resp = requests.get(
                        actual_url, headers=_HEADERS, timeout=8
                    )
                    if page_resp.status_code == 200:
                        emails = extract_emails_from_text(page_resp.text)
                        for email in emails[:2]:
                            results.append({
                                "name": "",
                                "company": "",
                                "email": email,
                                "website": actual_url,
                                "country": "",
                            })
                except Exception:
                    continue

            if len(results) >= max_results:
                break

    except Exception:
        pass

    return results[:max_results]

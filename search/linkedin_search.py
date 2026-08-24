"""
LinkedIn Search Adapter — discovers buyer leads from LinkedIn profiles.

Uses Google dorking with site:linkedin.com to find profiles
of professionals in the target product's import/wholesale space.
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
    Search Google for LinkedIn profiles of buyers/importers
    matching the keyword. LinkedIn rarely exposes emails publicly,
    so this adapter focuses on capturing profile URLs and names.
    """
    results = []
    query = f"site:linkedin.com/in {keyword} importer buyer"

    try:
        url = "https://www.google.com/search"
        params = {"q": query, "num": 10}
        resp = requests.get(url, params=params, headers=_HEADERS, timeout=10)
        if resp.status_code != 200:
            return results

        soup = BeautifulSoup(resp.text, "html.parser")

        for link_tag in soup.find_all("a", href=True):
            href = link_tag["href"]
            if "/url?q=" in href and "linkedin.com" in href:
                actual_url = href.split("/url?q=")[1].split("&")[0]
                # Extract name from the link text
                text = link_tag.get_text(strip=True)
                name = text.split(" - ")[0] if " - " in text else text
                name = name.split(" | ")[0] if " | " in name else name

                results.append({
                    "name": name[:80],
                    "company": "",
                    "email": "",
                    "website": actual_url,
                    "country": "",
                })

            if len(results) >= max_results:
                break

    except Exception:
        pass

    return results[:max_results]

"""
Business Directory Adapter — scrapes online directories for buyer contacts.

Targets popular B2B directories (e.g. Alibaba, TradeIndia, ExportHub)
to find companies that buy/import the target product.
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
    Search Google for business-directory listings of buyers
    dealing in the target keyword.
    """
    results = []
    directories = [
        "alibaba.com", "indiamart.com", "tradekey.com",
        "exporthub.com", "tradeindia.com",
    ]

    for directory in directories:
        query = f"site:{directory} {keyword} buyer contact email"
        try:
            url = "https://www.google.com/search"
            params = {"q": query, "num": 5}
            resp = requests.get(url, params=params, headers=_HEADERS, timeout=10)
            if resp.status_code != 200:
                continue

            soup = BeautifulSoup(resp.text, "html.parser")

            for link_tag in soup.find_all("a", href=True):
                href = link_tag["href"]
                if "/url?q=" in href and directory in href:
                    actual_url = href.split("/url?q=")[1].split("&")[0]
                    try:
                        page_resp = requests.get(
                            actual_url, headers=_HEADERS, timeout=8
                        )
                        if page_resp.status_code == 200:
                            emails = extract_emails_from_text(page_resp.text)
                            page_soup = BeautifulSoup(page_resp.text, "html.parser")
                            title = page_soup.title.string if page_soup.title else ""

                            for email in emails[:2]:
                                results.append({
                                    "name": "",
                                    "company": title.strip()[:100] if title else "",
                                    "email": email,
                                    "website": actual_url,
                                    "country": "",
                                })
                    except Exception:
                        continue

            if len(results) >= max_results:
                break

        except Exception:
            continue

    return results[:max_results]

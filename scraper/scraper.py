"""
Pull apartment listings near UC Davis from a public search page.
Writes a raw CSV under data/raw/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import re
import time
from typing import Any

import pandas as pd
import requests
from bs4 import BeautifulSoup
from loguru import logger
from tqdm import tqdm

from utils.helpers import ensure_data_dirs, parse_price, raw_listings_csv

# Sacramento CL search filtered for Davis (close to campus)
SEARCH_URL = "https://sacramento.craigslist.org/search/apa"
DEFAULT_PARAMS = {"query": "davis"}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}


def fetch_page(url: str, params: dict[str, Any], retries: int = 4) -> str | None:
    # fetch page with simple backoff
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
            resp.raise_for_status()
            return resp.text
        except Exception as exc:  # noqa: BLE001 - keep scraper running
            last_err = exc
            wait = 1.5 * (attempt + 1)
            logger.warning("request failed (try {}): {}", attempt + 1, exc)
            time.sleep(wait)
    logger.error("giving up on url after retries: {}", last_err)
    return None


def extract_json_types(html: str) -> list[str]:
    """Read schema.org block for housing @type if present."""
    match = re.search(
        r'id="ld_searchpage_results"\s*>\s*(\{.*?\})\s*</script>',
        html,
        re.DOTALL,
    )
    if not match:
        return []
    try:
        payload = json.loads(match.group(1))
    except json.JSONDecodeError:
        return []
    out: list[str] = []
    for row in payload.get("itemListElement", []):
        item = row.get("item") or {}
        out.append(str(item.get("@type", "")).strip() or "Unknown")
    return out


def parse_listings(html: str) -> list[dict[str, str]]:
    """Parse rows from the search HTML."""
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.find_all("li", class_="cl-static-search-result")
    types = extract_json_types(html)

    listings: list[dict[str, str]] = []
    for idx, li in enumerate(rows):
        title_el = li.select_one(".title")
        price_el = li.select_one(".price")
        loc_el = li.select_one(".location")

        title = title_el.get_text(strip=True) if title_el else ""
        price_raw = price_el.get_text(strip=True) if price_el else ""
        location = loc_el.get_text(strip=True) if loc_el else ""

        htype = types[idx] if idx < len(types) else ""

        # skip broken rows
        if not title or parse_price(price_raw) is None:
            continue

        listings.append(
            {
                "title": title,
                "price": price_raw,
                "location": location,
                "housing_type": htype or "Unknown",
            }
        )
    return listings


def scrape_all_pages(max_pages: int = 6) -> list[dict[str, str]]:
    """Walk numbered result pages until empty or max_pages."""
    all_rows: list[dict[str, str]] = []
    for page in tqdm(range(max_pages), desc="pages"):
        params = dict(DEFAULT_PARAMS)
        if page > 0:
            params["s"] = page * 120

        html = fetch_page(SEARCH_URL, params)
        if not html:
            break

        chunk = parse_listings(html)
        if not chunk:
            logger.info("no rows on page {}, stopping", page)
            break

        all_rows.extend(chunk)

    return all_rows


def main() -> None:
    ensure_data_dirs()
    logger.info("starting scrape")
    rows = scrape_all_pages()
    if not rows:
        logger.error("no listings scraped; check network or page layout")
        return

    df = pd.DataFrame(rows)
    out_path = raw_listings_csv()
    df.to_csv(out_path, index=False)
    logger.info("wrote {} rows to {}", len(df), out_path)


if __name__ == "__main__":
    main()

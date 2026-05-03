"""Small shared helpers for paths and parsing."""

from __future__ import annotations

import re
from pathlib import Path

# project root (parent of utils/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DB_PATH = PROJECT_ROOT / "database" / "housing_intelligence.db"


def ensure_data_dirs() -> None:
    # make sure folders exist before we write files
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def raw_listings_csv() -> Path:
    return RAW_DIR / "listings_raw.csv"


def processed_listings_csv() -> Path:
    return PROCESSED_DIR / "listings_clean.csv"


def parse_price(text: str) -> int | None:
    """Turn '$2,445' into 2445. Returns None if it doesn't look like rent."""
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    if not digits:
        return None
    value = int(digits)
    if value < 100 or value > 50000:
        return None
    return value


def normalize_location(name: str) -> str:
    """Light cleanup for neighborhood / city names."""
    if not name or not isinstance(name, str):
        return ""
    cleaned = " ".join(name.split())
    return cleaned.strip().title()

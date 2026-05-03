"""
Load raw CSV, clean fields, write processed CSV.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from loguru import logger

from utils.helpers import (
    ensure_data_dirs,
    normalize_location,
    parse_price,
    processed_listings_csv,
    raw_listings_csv,
)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    # drop rows missing important fields
    df = df.copy()
    df["price_int"] = df["price"].astype(str).map(parse_price)
    df = df.dropna(subset=["title", "price_int", "location"])
    df["location"] = df["location"].astype(str).map(normalize_location)
    df = df[df["location"].str.len() > 0]

    # keep a tidy column name for downstream
    df["price"] = df["price_int"].astype(int)
    df = df.drop(columns=["price_int"])

    # normalize type labels a bit
    if "housing_type" in df.columns:
        df["housing_type"] = (
            df["housing_type"].astype(str).str.strip().replace({"": "Unknown"})
        )
    else:
        df["housing_type"] = "Unknown"

    return df.reset_index(drop=True)


def main() -> None:
    ensure_data_dirs()
    src = raw_listings_csv()
    if not src.exists():
        logger.error("missing raw file: {}", src)
        return

    # load raw CSV
    df = pd.read_csv(src)
    cleaned = clean_dataframe(df)

    out = processed_listings_csv()
    cleaned.to_csv(out, index=False)
    logger.info("wrote {} rows to {}", len(cleaned), out)


if __name__ == "__main__":
    main()

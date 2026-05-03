"""
Load cleaned CSV into SQLite.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from loguru import logger
from sqlalchemy.orm import Session

from database.db import Listing, clear_listings, get_engine, init_db
from utils.helpers import processed_listings_csv


def load_csv_to_db(csv_path) -> int:
    # insert into database
    engine = get_engine()
    init_db(engine)
    clear_listings(engine)

    df = pd.read_csv(csv_path)
    required = {"title", "price", "location", "housing_type"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"csv missing columns: {sorted(missing)}")

    rows = []
    with Session(engine) as session:
        # insert into database
        for _, row in df.iterrows():
            listing = Listing(
                title=str(row["title"])[:500],
                price=int(row["price"]),
                location=str(row["location"])[:200],
                listing_type=str(row["housing_type"])[:100],
            )
            rows.append(listing)

        session.add_all(rows)
        session.commit()

    return len(rows)


def main() -> None:
    path = processed_listings_csv()
    if not path.exists():
        logger.error("missing processed file: {}", path)
        return

    count = load_csv_to_db(path)
    logger.info("loaded {} rows", count)


if __name__ == "__main__":
    main()

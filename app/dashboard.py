"""
Streamlit dashboard for housing listings.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

# allow imports when running from repo root or app folder
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.helpers import DB_PATH  # noqa: E402


@st.cache_resource
def db_engine():
    url = f"sqlite:///{DB_PATH}"
    return create_engine(url, future=True)


def load_listings() -> pd.DataFrame:
    engine = db_engine()
    query = text("SELECT id, title, price, location, type FROM listings")
    with engine.connect() as conn:
        return pd.read_sql_query(query, conn)


def main() -> None:
    st.set_page_config(page_title="UC Davis Housing", layout="wide")
    st.title("UC Davis Housing Intelligence")
    st.caption("Rental listings pulled from a public search near Davis, CA.")

    if not DB_PATH.exists():
        st.error("Database file not found. Run the scraper, clean, and load steps first.")
        st.stop()

    df = load_listings()
    if df.empty:
        st.warning("No rows in the database yet.")
        st.stop()

    # sidebar filters
    locations = sorted(df["location"].dropna().unique().tolist())
    min_price = int(df["price"].min())
    max_price = int(df["price"].max())

    st.sidebar.header("Filters")
    loc_pick = st.sidebar.multiselect("Location", options=locations, default=locations)
    price_range = st.sidebar.slider(
        "Price range",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
    )

    filtered = df[df["location"].isin(loc_pick)]
    filtered = filtered[
        (filtered["price"] >= price_range[0]) & (filtered["price"] <= price_range[1])
    ]

    if filtered.empty:
        st.warning("No listings match the filters.")
        st.stop()

    st.subheader("Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Average rent", f"${filtered['price'].mean():,.0f}")
    col2.metric("Median rent", f"${filtered['price'].median():,.0f}")
    col3.metric("Listings shown", f"{len(filtered):,}")

    left, right = st.columns(2)

    with left:
        st.markdown("**Price distribution**")
        fig_hist = px.histogram(
            filtered,
            x="price",
            nbins=30,
            labels={"price": "Monthly rent ($)", "count": "Listings"},
        )
        fig_hist.update_layout(margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig_hist, use_container_width=True)

    with right:
        st.markdown("**Listings by location**")
        counts = (
            filtered.groupby("location", as_index=False)
            .size()
            .rename(columns={"size": "listings"})
            .sort_values("listings", ascending=False)
        )
        fig_bar = px.bar(
            counts,
            x="location",
            y="listings",
            labels={"location": "Location", "listings": "Count"},
        )
        fig_bar.update_layout(margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Top expensive listings")
    top = filtered.sort_values("price", ascending=False).head(15)
    st.dataframe(
        top[["title", "price", "location", "type"]].rename(
            columns={"type": "housing type"}
        ),
        use_container_width=True,
        hide_index=True,
    )


if __name__ == "__main__":
    main()

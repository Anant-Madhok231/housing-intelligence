"""
SQLite helpers using SQLAlchemy.
"""

from __future__ import annotations

from sqlalchemy import Integer, String, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from utils.helpers import DB_PATH, ensure_data_dirs


class Base(DeclarativeBase):
    pass


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    listing_type: Mapped[str] = mapped_column("type", String(100), nullable=False)


def get_engine():
    ensure_data_dirs()
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    url = f"sqlite:///{DB_PATH}"
    return create_engine(url, future=True)


def init_db(engine) -> None:
    # create tables if missing
    Base.metadata.create_all(engine)


def clear_listings(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM listings"))

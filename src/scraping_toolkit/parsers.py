"""Reusable HTML parsers & data cleaners for product cards and tables."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd
from bs4 import BeautifulSoup


def parse_price_idr(raw_price: str, usd_to_idr: float = 16000.0) -> int | None:
    """Normalize Indonesian Rupiah or USD strings into integer IDR."""
    text = (raw_price or "").strip()
    if not text or "unavailable" in text.lower() or "habis" in text.lower():
        return None
    if "$" in text or "usd" in text.lower():
        match = re.search(r"([0-9]+(?:[.,][0-9]+)?)", text)
        if not match:
            return None
        usd = float(match.group(1).replace(",", "."))
        return int(round(usd * usd_to_idr))
    digits = re.sub(r"[^0-9]", "", text)
    return int(digits) if digits else None


def parse_rating(raw_rating: str) -> float | None:
    """Extract numeric rating (0.0-5.0) from noisy text such as 'Rating: 4.7 / 5'."""
    match = re.search(r"([0-5](?:[.,][0-9]+)?)", raw_rating or "")
    if not match:
        return None
    val = float(match.group(1).replace(",", "."))
    return round(val, 2) if 0.0 <= val <= 5.0 else None


def parse_catalog_cards(html: str, card_selector: str = ".product-card") -> list[dict[str, Any]]:
    """Parse e-commerce style product cards from HTML into structured dictionaries."""
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict[str, Any]] = []
    for card in soup.select(card_selector):
        title_el = card.select_one(".product-title")
        price_el = card.select_one(".product-price")
        rating_el = card.select_one(".product-rating")
        cat_el = card.select_one(".product-category")
        rows.append(
            {
                "title": title_el.get_text(strip=True) if title_el else "",
                "raw_price": price_el.get_text(strip=True) if price_el else "",
                "price_idr": parse_price_idr(price_el.get_text(strip=True) if price_el else ""),
                "rating": parse_rating(rating_el.get_text(strip=True) if rating_el else ""),
                "category": cat_el.get_text(strip=True) if cat_el else "Umum",
            }
        )
    return rows


def clean_catalog_records(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Remove invalid titles, missing prices, and duplicate products."""
    df = pd.DataFrame(records)
    if df.empty:
        return df
    df["title"] = df["title"].astype(str).str.strip()
    invalid_titles = {"", "unknown product", "n/a", "none"}
    df = df[~df["title"].str.lower().isin(invalid_titles)]
    df = df.dropna(subset=["price_idr"])
    df = df.drop_duplicates(subset=["title", "price_idr"]).reset_index(drop=True)
    df["price_idr"] = df["price_idr"].astype(int)
    return df


def parse_html_tables(html: str) -> list[pd.DataFrame]:
    """Extract all HTML <table> elements into a list of clean DataFrames."""
    soup = BeautifulSoup(html, "html.parser")
    tables: list[pd.DataFrame] = []
    for table in soup.find_all("table"):
        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        body_rows: list[list[str]] = []
        for tr in table.find_all("tr"):
            cells = [td.get_text(strip=True) for td in tr.find_all("td")]
            if cells:
                body_rows.append(cells)
        if not body_rows:
            continue
        if headers and len(headers) == len(body_rows[0]):
            tables.append(pd.DataFrame(body_rows, columns=headers))
        else:
            tables.append(pd.DataFrame(body_rows))
    return tables

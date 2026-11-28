"""Offline unit tests for scraping_toolkit."""

from pathlib import Path

from scraping_toolkit.parsers import (
    clean_catalog_records,
    parse_catalog_cards,
    parse_html_tables,
    parse_price_idr,
    parse_rating,
)
from scraping_toolkit.pipeline import run_local_demo_pipeline


def test_price_and_rating_normalization() -> None:
    assert parse_price_idr("Rp 65.000") == 65000
    assert parse_price_idr("$10.00", usd_to_idr=16000) == 160000
    assert parse_price_idr("Price Unavailable") is None
    assert parse_rating("Rating: 4.85 / 5") == 4.85
    assert parse_rating("Invalid") is None


def test_card_parsing_and_deduplication() -> None:
    sample = Path(__file__).resolve().parents[1] / "examples" / "sample_catalog.html"
    raw = parse_catalog_cards(sample.read_text(encoding="utf-8"))
    assert len(raw) == 5
    clean = clean_catalog_records(raw)
    # Drops 1 duplicate + 1 invalid/unavailable item -> 3 clean products
    assert len(clean) == 3
    assert set(clean["title"]) == {
        "Kopi Arabika Bromo 250g",
        "Batik Tulis Pasuruan",
        "Keripik Apel Malang 200g",
    }


def test_html_table_extraction() -> None:
    html = (
        "<table><tr><th>Kota</th><th>Pasar</th></tr><tr><td>Pasuruan</td><td>12</td></tr></table>"
    )
    tables = parse_html_tables(html)
    assert len(tables) == 1
    assert list(tables[0].columns) == ["Kota", "Pasar"]
    assert tables[0].iloc[0]["Pasar"] == "12"


def test_local_demo_pipeline(tmp_path: Path) -> None:
    sample = Path(__file__).resolve().parents[1] / "examples" / "sample_catalog.html"
    manifest = run_local_demo_pipeline(sample, tmp_path)
    assert manifest["raw_count"] == 5
    assert manifest["clean_count"] == 3
    assert manifest["dropped_count"] == 2
    assert (tmp_path / "products_clean.csv").exists()
    assert (tmp_path / "products_clean.json").exists()
    assert (tmp_path / "run_manifest.json").exists()

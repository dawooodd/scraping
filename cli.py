"""CLI entry point for Polite Web Scraping Toolkit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scraping_toolkit.client import PoliteHttpClient
from scraping_toolkit.parsers import clean_catalog_records, parse_catalog_cards, parse_html_tables
from scraping_toolkit.pipeline import run_local_demo_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Polite Web Scraping & Data Extraction Toolkit")
    parser.add_argument("--demo", action="store_true", help="Run offline demo on bundled HTML")
    parser.add_argument("--url", type=str, help="Live webpage URL to scrape tables/cards from")
    parser.add_argument("--out", type=str, default="output", help="Output folder path")
    args = parser.parse_args()

    out_dir = Path(args.out)
    if args.demo or not args.url:
        sample = Path(__file__).resolve().parent / "examples" / "sample_catalog.html"
        manifest = run_local_demo_pipeline(sample, out_dir)
        print(json.dumps(manifest, indent=2, ensure_ascii=False))
        return

    client = PoliteHttpClient()
    html = client.get_text(args.url)
    cards = clean_catalog_records(parse_catalog_cards(html))
    tables = parse_html_tables(html)
    out_dir.mkdir(parents=True, exist_ok=True)
    if not cards.empty:
        cards.to_csv(out_dir / "scraped_cards.csv", index=False)
    for idx, df in enumerate(tables, 1):
        df.to_csv(out_dir / f"scraped_table_{idx}.csv", index=False)
    print(f"Done! Extracted {len(cards)} cards and {len(tables)} HTML tables into {out_dir}")


if __name__ == "__main__":
    main()

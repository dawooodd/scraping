"""End-to-end extraction, cleaning, export, and audit manifest pipeline."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scraping_toolkit.parsers import clean_catalog_records, parse_catalog_cards


def run_local_demo_pipeline(html_path: Path, output_dir: Path) -> dict[str, Any]:
    """Execute scraping, cleaning, and CSV/JSON export on a local HTML snapshot."""
    output_dir.mkdir(parents=True, exist_ok=True)
    html = html_path.read_text(encoding="utf-8")
    raw_records = parse_catalog_cards(html)
    clean_df = clean_catalog_records(raw_records)

    csv_path = output_dir / "products_clean.csv"
    json_path = output_dir / "products_clean.json"
    manifest_path = output_dir / "run_manifest.json"

    clean_df.to_csv(csv_path, index=False)
    clean_df.to_json(json_path, orient="records", indent=2, force_ascii=False)

    manifest = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_file": str(html_path.name),
        "raw_count": len(raw_records),
        "clean_count": int(len(clean_df)),
        "dropped_count": len(raw_records) - int(len(clean_df)),
        "avg_price_idr": round(float(clean_df["price_idr"].mean()), 2) if not clean_df.empty else 0,
        "outputs": [csv_path.name, json_path.name],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

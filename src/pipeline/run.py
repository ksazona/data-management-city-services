from __future__ import annotations

from pathlib import Path
import pandas as pd
import pandera as pa

from .transform import normalize_assets, normalize_requests, quarantine_requests, merge_requests_assets
from .schemas import ENRICHED_SCHEMA
from .export import export_csv, export_parquet, export_sqlite
from .quality_report import build_quality_report


ROOT = Path(__file__).resolve().parents[2]

RAW_ASSETS = ROOT / "data" / "raw" / "assets.csv"
RAW_REQUESTS = ROOT / "data" / "raw" / "service_requests.csv"

CLEAN_DIR = ROOT / "data" / "clean"
QUAR_DIR = ROOT / "data" / "quarantine"
REPORTS_DIR = ROOT / "reports"


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    QUAR_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    assets_raw = pd.read_csv(RAW_ASSETS)
    requests_raw = pd.read_csv(RAW_REQUESTS)

    assets = normalize_assets(assets_raw)
    requests = normalize_requests(requests_raw)

    quarantine = quarantine_requests(requests, assets)
    export_csv(quarantine, QUAR_DIR / "invalid_requests.csv")

    bad_ids = set(quarantine["request_id"].unique())
    requests_ok = requests[~requests["request_id"].isin(bad_ids)].copy()

    enriched = merge_requests_assets(requests_ok, assets)

    # schema validation, write failures if there are any
    try:
        validated = ENRICHED_SCHEMA.validate(enriched, lazy=True)
    except pa.errors.SchemaErrors as e:
        export_csv(e.failure_cases, QUAR_DIR / "schema_failures.csv")
        raise

    export_csv(validated, CLEAN_DIR / "service_requests_enriched.csv")
    export_parquet(validated, CLEAN_DIR / "service_requests_enriched.parquet")
    export_sqlite(validated, CLEAN_DIR / "service_requests.sqlite", table_name="service_requests_enriched")

    report_md = build_quality_report(requests_raw, quarantine, validated)
    (REPORTS_DIR / "quality_report.md").write_text(report_md, encoding="utf-8")

    print("Wrote outputs:")
    print(f"- {CLEAN_DIR / 'service_requests_enriched.csv'}")
    print(f"- {CLEAN_DIR / 'service_requests_enriched.parquet'}")
    print(f"- {CLEAN_DIR / 'service_requests.sqlite'}")
    print(f"- {QUAR_DIR / 'invalid_requests.csv'}")
    print(f"- {REPORTS_DIR / 'quality_report.md'}")


if __name__ == "__main__":
    main()
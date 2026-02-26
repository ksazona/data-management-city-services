import pandas as pd
from src.pipeline.transform import normalize_assets, normalize_requests, quarantine_requests


def test_quarantine_catches_unknown_assets_and_bad_dates():
    assets_raw = pd.read_csv("data/raw/assets.csv")
    req_raw = pd.read_csv("data/raw/service_requests.csv")

    assets = normalize_assets(assets_raw)
    req = normalize_requests(req_raw)

    q = quarantine_requests(req, assets)

    reasons = set(q["quarantine_reason"].unique())
    assert "invalid_created_ts" in reasons
    assert "unknown_asset_id" in reasons
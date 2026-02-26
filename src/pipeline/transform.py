from __future__ import annotations

import pandas as pd

# categories that require asset_id
ASSET_REQUIRED_CATEGORIES = {
    "streetlight out",
    "traffic signal issue",
    "bench repair",
    "bike rack damage",
}

PRIORITY_ALLOWED = {"low", "medium", "high"}
STATUS_ALLOWED = {"open", "closed"}


def normalize_assets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    for c in ["asset_id", "asset_type", "status", "zone"]:
        df[c] = df[c].astype(str).str.strip()

    df["asset_id"] = df["asset_id"].str.upper()
    df["asset_status"] = df["status"].str.lower()
    df["zone"] = df["zone"].str.upper()

    df["install_date"] = pd.to_datetime(df["install_date"], errors="coerce")
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

    # drop duplicate assets by id, keep last occurrence if duplicates exist
    df = df.drop_duplicates(subset=["asset_id"], keep="last")

    return df[["asset_id", "asset_type", "install_date", "asset_status", "zone", "lat", "lon"]]


def normalize_requests(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    for c in ["request_id", "category", "priority", "status", "zone", "asset_id"]:
        df[c] = df[c].astype(str).str.strip()

    df["request_id"] = df["request_id"].str.upper()
    df["category"] = df["category"].str.lower().str.replace(r"\s+", " ", regex=True)
    df["priority"] = df["priority"].str.lower()
    df["status"] = df["status"].str.lower()
    df["zone"] = df["zone"].str.upper()

    # Normalize empty asset_id to None
    df["asset_id"] = df["asset_id"].replace({"": None, "nan": None})
    df.loc[df["asset_id"].notna(), "asset_id"] = df.loc[df["asset_id"].notna(), "asset_id"].str.upper()

    df["created_ts"] = pd.to_datetime(df["created_ts"], errors="coerce")
    df["closed_ts"] = pd.to_datetime(df["closed_ts"], errors="coerce")

    # if status=open, force closed_ts null 
    df.loc[df["status"] == "open", "closed_ts"] = pd.NaT

    return df[
        ["request_id", "created_ts", "closed_ts", "category", "priority", "status", "zone", "asset_id", "description"]
    ]


def quarantine_requests(requests_norm: pd.DataFrame, assets_norm: pd.DataFrame) -> pd.DataFrame:
    
    # return rows to quarantine with a reason column
    q_parts: list[pd.DataFrame] = []

    bad_created = requests_norm[requests_norm["created_ts"].isna()].copy()
    if len(bad_created):
        bad_created["quarantine_reason"] = "invalid_created_ts"
        q_parts.append(bad_created)

    # invalid enums
    bad_priority = requests_norm[~requests_norm["priority"].isin(PRIORITY_ALLOWED)].copy()
    if len(bad_priority):
        bad_priority["quarantine_reason"] = "invalid_priority"
        q_parts.append(bad_priority)

    bad_status = requests_norm[~requests_norm["status"].isin(STATUS_ALLOWED)].copy()
    if len(bad_status):
        bad_status["quarantine_reason"] = "invalid_status"
        q_parts.append(bad_status)

    needs_asset = requests_norm["category"].isin(ASSET_REQUIRED_CATEGORIES)

    missing_asset = requests_norm[needs_asset & requests_norm["asset_id"].isna()].copy()
    if len(missing_asset):
        missing_asset["quarantine_reason"] = "asset_required_missing_asset_id"
        q_parts.append(missing_asset)

    known_assets = set(assets_norm["asset_id"].dropna().unique())
    unknown_asset = requests_norm[requests_norm["asset_id"].notna() & ~requests_norm["asset_id"].isin(known_assets)].copy()
    if len(unknown_asset):
        unknown_asset["quarantine_reason"] = "unknown_asset_id"
        q_parts.append(unknown_asset)

    if not q_parts:
        return requests_norm.head(0).assign(quarantine_reason=pd.Series(dtype="object"))

    q = pd.concat(q_parts, ignore_index=True)

    # keep one row per request per reason
    q = q.drop_duplicates(subset=["request_id", "quarantine_reason"])

    return q


def merge_requests_assets(requests_ok: pd.DataFrame, assets_norm: pd.DataFrame) -> pd.DataFrame:
    merged = requests_ok.merge(
        assets_norm,
        on="asset_id",
        how="left",
        validate="many_to_one",  # integrity check
        suffixes=("", "_asset"),
    )
    return merged
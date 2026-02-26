from __future__ import annotations

import pandera as pa
from pandera import Column, DataFrameSchema, Check


ENRICHED_SCHEMA = DataFrameSchema(
    {
        "request_id": Column(str, Check.str_length(1, 30), nullable=False),
        "created_ts": Column("datetime64[ns]", nullable=False),
        "closed_ts": Column("datetime64[ns]", nullable=True),
        "category": Column(str, nullable=False),
        "priority": Column(str, Check.isin(["low", "medium", "high"]), nullable=False),
        "status": Column(str, Check.isin(["open", "closed"]), nullable=False),
        "zone": Column(str, Check.str_length(2, 3), nullable=False),
        "zone_asset": Column(str, Check.str_length(2, 3), nullable=True),

        "asset_id": Column(str, nullable=True),
        "description": Column(str, nullable=True),

        "asset_type": Column(str, nullable=True),
        "install_date": Column("datetime64[ns]", nullable=True),
        "asset_status": Column(str, Check.isin(["active", "retired"]), nullable=True),
        "lat": Column(float, Check.between(-90, 90), nullable=True),
        "lon": Column(float, Check.between(-180, 180), nullable=True),
    },
    strict=True,
)
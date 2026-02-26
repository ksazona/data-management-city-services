from __future__ import annotations

import pandas as pd


def build_quality_report(raw_requests: pd.DataFrame, quarantine: pd.DataFrame, enriched: pd.DataFrame) -> str:
    lines: list[str] = []
    lines.append("# Data Quality Report\n")

    lines.append("## Row counts\n")
    lines.append(f"- Raw requests: **{len(raw_requests):,}**")
    lines.append(f"- Quarantined requests (unique ids): **{quarantine['request_id'].nunique():,}**")
    lines.append(f"- Enriched clean rows: **{len(enriched):,}**\n")

    lines.append("## Quarantine reasons\n")
    if len(quarantine) == 0:
        lines.append("- (none)")
    else:
        counts = quarantine["quarantine_reason"].value_counts()
        for reason, c in counts.items():
            lines.append(f"- {reason}: **{c:,}**")

    lines.append("\n## Integrity checks (clean)\n")
    lines.append(f"- Duplicate request_id rows: **{enriched['request_id'].duplicated().sum():,}**")
    lines.append(f"- open with non-null closed_ts: **{((enriched['status']=='open') & enriched['closed_ts'].notna()).sum():,}**")

    # For categories requiring asset_id, enriched should have asset_id present (since we quarantined missing ones)
    required = enriched["category"].isin({"streetlight out", "traffic signal issue", "bench repair", "bike rack damage"})
    lines.append(f"- required-category rows missing asset_id: **{(required & enriched['asset_id'].isna()).sum():,}**")

    return "\n".join(lines) + "\n"
# Data Management Pipeline – City Services (311)

This repository demonstrates a reproducible data management pipeline that can be used for real-world municipal service request data (311) linked to city assets. The goal is to take messy, partially corrupted CSV inputs from multiple sources and produce a validated, enriched dataset suitable for downstream analysis and reporting.

All data in this repo is synthetic and created for demonstration purposes.

---

## Project Structure

--- 

```
data-management-city-services/
├── data/
│   ├── raw/                      # original messy input CSVs
│   ├── clean/                    # validated, enriched outputs
│   └── quarantine/               # quarantined invalid records
├── reports/                      # data quality reports
├── src/
│   └── pipeline/
│       ├── __init__.py
│       ├── transform.py          # normalization + business rules
│       ├── schemas.py            # schema validation (Pandera)
│       ├── quality_report.py     # data quality checks
│       ├── export.py             # CSV/Parquet/SQLite exports
│       └── run.py                # pipeline entrypoint
├── analysis/
│   └── volume_by_zone_category.py
├── tests/
│   └── test_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Raw Data Issues

The raw datasets intentionally contain common real-world problems:

- multiple timestamp formats and invalid dates  
- duplicate or inconsistent asset records  
- inconsistent casing in categorical fields (status, priority, category)  
- missing foreign keys (`asset_id`)  
- requests referencing unknown assets  
- invalid enum values for priority/status  
- malformed latitude/longitude values  
- corrupted CSV rows  

---

## Cleaning and Integrity Rules

The pipeline enforces the following guarantees on the cleaned, enriched dataset:

- timestamps parsed to datetime; invalid timestamps quarantined  
- categorical fields normalized to consistent casing  
- priority and status validated against allowed values  
- referential integrity enforced (`asset_id` must exist for categories that require assets)  
- duplicate assets deduplicated by `asset_id`  
- latitude/longitude coerced to numeric and range-validated  
- conditional business rules (some request categories require an `asset_id`)  
- consistent column names and ordering  
- enriched output created by joining service requests to asset metadata  

---

## Running the Pipeline

### Set up the environment

```bash

python -m venv .venv

.venv\Scripts\Activate.ps1   # Windows PowerShell

# or

source .venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### Run the pipeline

python -m src.pipeline.run

---

## Output files 

data/clean/service_requests_enriched.csv

data/clean/service_requests_enriched.parquet

data/clean/service_requests.sqlite

data/quarantine/invalid_requests.csv

reports/quality_report.md


All outputs are reproducible from the raw input data.

---

## Example of Cleaning + Data Enrichment 

### Raw Data

SR0042,2026-01-12 10:05,,Traffic Signal Issue,high,open,Z4,A1032,Install date invalid in assets

### Clean + enriched

request_id           = SR0042  
created_ts           = 2026-01-12 10:05:00  
status               = open  
priority             = high  
zone                 = Z4  
asset_id             = A1032  
asset_type           = Traffic Signal  
install_date         = NaT  
asset_status         = active  
lat                  = 59.3412  
lon                  = 18.0762  

---

## Quarantined example (missing required asset)

### Raw Data

SR0046,2026-01-12 12:00,2026-01-12 12:30,Streetlight Out,high,closed,Z2,,Asset missing but category requires it

### Result

Record quarantined with reason: asset_required_missing_asset_id

---

## Data Quality and Integrity Checks

The pipeline enforces the following integrity checks:

- no invalid timestamps in clean output
- referential integrity between service requests and assets
- allowed values for priority and status
- asset linkage is required for asset-dependent categories
- no duplicate request IDs in clean output

A summary of these checks is written to reports/quality_report.md

---

## Analysis example

The cleaned, enriched output can be used directly for analysis:

python analysis/top_regions.py

### Output:

## Analysis Example

```text
=== High-level summary ===
Total clean requests: 45
Open: 26
Closed: 19
```

```text
=== Top categories (overall) ===
streetlight out         18
bike rack damage         7
traffic signal issue     6
bench repair             6
graffiti                 5
pothole                  3
```

```text
=== Top zones (overall) ===
Z2    13
Z1     8
Z3     8
Z4     7
Z5     6
Z9     3
```

```text
=== Volume by zone x category (top zones/categories) ===
zone  bench repair  bike rack damage  graffiti  pothole  streetlight out  traffic signal issue
Z1                0                 0         1        0                6                     1
Z2                3                 0         1        2                4                     3
Z3                0                 5         2        0                1                     0
Z4                1                 0         1        0                3                     2
Z5                1                 2         0        1                4                     1
```

```text
=== Resolution time (closed only) ===
count    19.000000
mean      8.583333
std      13.650764
min       0.333333
25%       0.791667
50%       1.833333
75%       9.916667
max      49.666667
```

---

## Testing:

Run tests from the repo root:

pytest

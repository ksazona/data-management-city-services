import pandas as pd

PATH = "data/clean/service_requests_enriched.csv"

def main() -> None:
    df = pd.read_csv(PATH, parse_dates=["created_ts", "closed_ts"])

    # Basic counts
    total = len(df)
    open_count = (df["status"] == "open").sum()
    closed_count = (df["status"] == "closed").sum()

    print("=== High-level summary ===")
    print(f"Total clean requests: {total}")
    print(f"Open: {open_count}")
    print(f"Closed: {closed_count}")
    print()

    # Top categories overall
    print(" === Top categories (overall) ===")
    top_cat = df["category"].value_counts().head(10)
    print(top_cat.to_string())
    print()

    # Top zones overall
    print("=== Top zones (overall) ===")
    top_zone = df["zone"].value_counts().head(10)
    print(top_zone.to_string())
    print()

    # Zone x category matrix (top 5 zones, top 8 categories)
    top_zones = df["zone"].value_counts().head(5).index
    top_cats = df["category"].value_counts().head(8).index

    pivot = (
        df[df["zone"].isin(top_zones) & df["category"].isin(top_cats)]
        .pivot_table(index="zone", columns="category", values="request_id", aggfunc="count", fill_value=0)
        .sort_index()
    )

    print("=== Volume by zone x category (top zones/categories) ===")
    print(pivot.to_string())
    print()

    # Optional: resolution time summary (for closed tickets)
    closed = df[df["status"] == "closed"].copy()
    if len(closed):
        closed["resolution_hours"] = (closed["closed_ts"] - closed["created_ts"]).dt.total_seconds() / 3600
        print("=== Resolution time (closed only) ===")
        print(closed["resolution_hours"].describe().to_string())
        print()

if __name__ == "__main__":
    main()
"""Analyze order fulfillment data and create CSV summaries plus PNG charts."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "data" / "orders.csv"
OUTPUT = ROOT / "output"


def load_and_clean(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {
        "order_id", "order_time", "dispatch_time", "delivery_time", "status",
        "region", "hub", "route", "promised_hours", "delay_reason"
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {sorted(missing)}")

    for col in ["order_time", "dispatch_time", "delivery_time"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    df["status"] = df["status"].astype("string").str.strip().str.title()
    df["region"] = df["region"].astype("string").str.strip()
    df["hub"] = df["hub"].astype("string").str.strip()
    df["route"] = df["route"].astype("string").str.strip()
    df["promised_hours"] = pd.to_numeric(df["promised_hours"], errors="coerce")

    # Keep the first row if an order ID is duplicated; drop rows without key fields.
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    df = df.dropna(subset=["order_id", "order_time", "status", "region", "hub", "promised_hours"])

    delivered = df["status"].eq("Delivered")
    df["fulfillment_hours"] = (df["delivery_time"] - df["order_time"]).dt.total_seconds() / 3600
    df.loc[~delivered, "fulfillment_hours"] = pd.NA
    df["delay_hours"] = (df["fulfillment_hours"] - df["promised_hours"]).clip(lower=0)
    df.loc[~delivered, "delay_hours"] = pd.NA
    df["on_time"] = pd.NA
    df.loc[delivered, "on_time"] = df.loc[delivered, "fulfillment_hours"].le(df.loc[delivered, "promised_hours"]).map({True: "Yes", False: "No"})

    # A delivered row with missing/invalid delivery timestamp is not analytically usable.
    invalid_delivery = delivered & df["delivery_time"].isna()
    if invalid_delivery.any():
        df.loc[invalid_delivery, ["fulfillment_hours", "delay_hours", "on_time"]] = pd.NA
    return df


def make_outputs(df: pd.DataFrame) -> None:
    OUTPUT.mkdir(exist_ok=True)
    delivered = df[df["status"].eq("Delivered") & df["fulfillment_hours"].notna()].copy()
    total = len(df)
    delivered_count = len(delivered)
    on_time_count = int(delivered["on_time"].eq("Yes").sum())
    delayed_count = int(delivered["on_time"].eq("No").sum())
    kpis = pd.DataFrame([{
        "total_orders": total,
        "delivered_orders": delivered_count,
        "in_transit_orders": int(df["status"].eq("In Transit").sum()),
        "cancelled_orders": int(df["status"].eq("Cancelled").sum()),
        "on_time_delivery_pct": round(100 * on_time_count / delivered_count, 2) if delivered_count else 0,
        "avg_fulfillment_hours": round(delivered["fulfillment_hours"].mean(), 2) if delivered_count else 0,
        "delayed_orders": delayed_count,
    }])
    kpis.to_csv(OUTPUT / "kpi_summary.csv", index=False)

    region = delivered.groupby("region", as_index=False).agg(
        delivered_orders=("order_id", "count"),
        avg_fulfillment_hours=("fulfillment_hours", "mean"),
        delayed_orders=("on_time", lambda s: int(s.eq("No").sum())),
        on_time_orders=("on_time", lambda s: int(s.eq("Yes").sum())),
    )
    region["on_time_pct"] = (100 * region["on_time_orders"] / region["delivered_orders"]).round(2)
    region["avg_fulfillment_hours"] = region["avg_fulfillment_hours"].round(2)
    region.sort_values("on_time_pct").to_csv(OUTPUT / "region_summary.csv", index=False)

    hub = delivered.groupby("hub", as_index=False).agg(
        delivered_orders=("order_id", "count"),
        avg_fulfillment_hours=("fulfillment_hours", "mean"),
        delayed_orders=("on_time", lambda s: int(s.eq("No").sum())),
    )
    hub["avg_fulfillment_hours"] = hub["avg_fulfillment_hours"].round(2)
    hub["delay_pct"] = (100 * hub["delayed_orders"] / hub["delivered_orders"]).round(2)
    hub.sort_values("delay_pct", ascending=False).to_csv(OUTPUT / "hub_summary.csv", index=False)

    reasons = delivered[delivered["on_time"].eq("No")].groupby("delay_reason", as_index=False).agg(
        delayed_orders=("order_id", "count"),
        avg_hours_over_promise=("delay_hours", "mean"),
    )
    reasons["avg_hours_over_promise"] = reasons["avg_hours_over_promise"].round(2)
    reasons.sort_values("delayed_orders", ascending=False).to_csv(OUTPUT / "delay_reason_summary.csv", index=False)

    route = delivered.groupby("route", as_index=False).agg(
        delivered_orders=("order_id", "count"),
        delayed_orders=("on_time", lambda s: int(s.eq("No").sum())),
        avg_fulfillment_hours=("fulfillment_hours", "mean"),
    )
    route = route[route["delivered_orders"] >= 3].copy()
    route["delay_pct"] = (100 * route["delayed_orders"] / route["delivered_orders"]).round(2)
    route["avg_fulfillment_hours"] = route["avg_fulfillment_hours"].round(2)
    route.sort_values(["delay_pct", "delayed_orders"], ascending=False).head(10).to_csv(OUTPUT / "top_delay_routes.csv", index=False)

    # Charts are simple and intentionally readable for a beginner portfolio project.
    if not region.empty:
        ax = region.sort_values("on_time_pct").plot(
            x="region", y="on_time_pct", kind="bar", legend=False, figsize=(8, 4), rot=0
        )
        ax.set_title("On-time Delivery Rate by Region")
        ax.set_xlabel("Region")
        ax.set_ylabel("On-time delivery (%)")
        ax.set_ylim(0, 100)
        plt.tight_layout()
        plt.savefig(OUTPUT / "on_time_by_region.png", dpi=160)
        plt.close()

    if not reasons.empty:
        ax = reasons.sort_values("delayed_orders").plot(
            x="delay_reason", y="delayed_orders", kind="barh", legend=False, figsize=(8, 4)
        )
        ax.set_title("Late Deliveries by Delay Reason")
        ax.set_xlabel("Delayed orders")
        ax.set_ylabel("Delay reason")
        plt.tight_layout()
        plt.savefig(OUTPUT / "delay_reasons.png", dpi=160)
        plt.close()

    # Write a cleaned dataset containing the calculated fields for Excel/SQL use.
    df.to_csv(OUTPUT / "cleaned_orders.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    print("Analysis complete. Files saved in:", OUTPUT)
    print(kpis.to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to orders CSV")
    args = parser.parse_args()
    df = load_and_clean(args.input)
    make_outputs(df)


if __name__ == "__main__":
    main()

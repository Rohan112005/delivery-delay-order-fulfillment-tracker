"""Generate a reproducible sample order-fulfillment dataset."""
from __future__ import annotations
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "orders.csv"
random.seed(42)

regions = {
    "North": ["Delhi Hub", "Jaipur Hub", "Lucknow Hub"],
    "South": ["Hyderabad Hub", "Chennai Hub", "Bengaluru Hub"],
    "West": ["Mumbai Hub", "Pune Hub", "Ahmedabad Hub"],
    "East": ["Kolkata Hub", "Bhubaneswar Hub", "Patna Hub"],
}
reason_weights = [
    ("Traffic", 26),
    ("Hub backlog", 22),
    ("High order volume", 18),
    ("Weather", 14),
    ("Vehicle breakdown", 10),
    ("Address issue", 10),
]
reasons, weights = zip(*reason_weights)

rows = []
start = datetime(2026, 10, 1, 6, 0, 0)
for i in range(1, 301):
    order_time = start + timedelta(minutes=random.randint(0, 60 * 24 * 60))
    region = random.choice(list(regions))
    hub = random.choice(regions[region])
    route = f"{hub.replace(' Hub', '')} - Zone {random.randint(1, 5)}"
    promised_hours = random.choice([12, 18, 24, 30, 36])
    status_roll = random.random()
    if status_roll < 0.06:
        status = "Cancelled"
    elif status_roll < 0.12:
        status = "In Transit"
    else:
        status = "Delivered"

    if status == "Cancelled":
        dispatch_time = None
        delivery_time = None
        delay_reason = "Cancelled"
    else:
        dispatch_time = order_time + timedelta(hours=random.uniform(0.5, 5.5))
        if status == "In Transit":
            delivery_time = None
            delay_reason = "Pending"
        else:
            # Most orders arrive close to the promise; the tail creates visible delays.
            if random.random() < 0.29:
                total_hours = promised_hours + random.uniform(1, 18)
                delay_reason = random.choices(reasons, weights=weights, k=1)[0]
            else:
                total_hours = random.uniform(5, max(6, promised_hours - 0.5))
                delay_reason = "None"
            delivery_time = order_time + timedelta(hours=total_hours)

    rows.append({
        "order_id": f"ORD{i:04d}",
        "order_time": order_time.strftime("%Y-%m-%d %H:%M:%S"),
        "dispatch_time": dispatch_time.strftime("%Y-%m-%d %H:%M:%S") if dispatch_time else "",
        "delivery_time": delivery_time.strftime("%Y-%m-%d %H:%M:%S") if delivery_time else "",
        "status": status,
        "region": region,
        "hub": hub,
        "route": route,
        "promised_hours": promised_hours,
        "delay_reason": delay_reason,
    })

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} sample orders to {OUT}")

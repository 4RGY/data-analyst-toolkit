#!/usr/bin/env python3
"""make_sample.py — generate the synthetic sales dataset (data/sales_sample.csv).

Intentionally messy: includes missing values, duplicates, whitespace in headers,
mixed types, and outliers — so clean.py has real work to do.
"""
from __future__ import annotations

import random
from pathlib import Path

random.seed(42)

PRODUCTS = ["Wireless Mouse", "Mech Keyboard", "USB-C Hub", "Monitor Arm", "Desk Lamp"]
REGIONS = ["Jakarta", "Bandung", "Surabaya", "Medan", "Bali"]
CHANNELS = ["Online", "Retail", "Marketplace"]

rows = []
header = [" Order ID", "Product ", "Region", "Channel", "Quantity", "UnitPrice", "OrderDate"]
for i in range(1, 401):
    product = random.choice(PRODUCTS)
    region = random.choice(REGIONS)
    channel = random.choice(CHANNELS)
    qty = random.choices([1, 2, 3, 5, 10, ""], weights=[40, 25, 15, 10, 8, 2])[0]
    price = round(random.uniform(50, 900), 2)
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    date = f"2026-{month:02d}-{day:02d}"
    rows.append([f"ORD-{i:05d}", product, region, channel, qty, price, date])

# Inject a handful of full duplicate rows
rows += rows[10:18]

# Inject a few outlier prices
for j in (30, 120, 250):
    rows[j][5] = round(random.uniform(5000, 12000), 2)

out = Path(__file__).parent / "data" / "sales_sample.csv"
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", encoding="utf-8") as f:
    f.write(",".join(header) + "\n")
    for r in rows:
        f.write(",".join(str(x) for x in r) + "\n")
print(f"✓ wrote {len(rows)} rows -> {out}")

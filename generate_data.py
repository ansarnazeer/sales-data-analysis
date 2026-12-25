"""Generate a realistic synthetic retail sales dataset.

The data is synthetic (generated with a fixed random seed so results are
reproducible) but modelled on a small Indian retail store: product
categories, seasonal demand, weekend uplift, discounts and returns.
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

PRODUCTS = {
    "Electronics": [("Wireless Earbuds", 1999), ("Smart Watch", 3499), ("Bluetooth Speaker", 1499), ("Power Bank", 999)],
    "Clothing": [("Cotton T-Shirt", 599), ("Denim Jeans", 1499), ("Hoodie", 1299), ("Sneakers", 2499)],
    "Home & Kitchen": [("Mixer Grinder", 2799), ("Non-stick Pan", 899), ("Water Bottle", 499), ("Desk Lamp", 799)],
    "Groceries": [("Basmati Rice 5kg", 549), ("Coffee Powder 500g", 349), ("Olive Oil 1L", 649), ("Almonds 500g", 899)],
    "Beauty": [("Face Wash", 299), ("Moisturiser", 449), ("Sunscreen SPF 50", 399), ("Shampoo", 349)],
}
REGIONS = ["South", "North", "West", "East", "Central"]
CHANNELS = ["Online", "In-store"]

dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
rows = []
order_id = 1000

for date in dates:
    # Seasonal demand: festive peak Oct-Nov, dip in Feb; weekend uplift.
    seasonal = 1.0 + 0.45 * np.exp(-((date.dayofyear - 300) ** 2) / (2 * 35**2))
    seasonal -= 0.15 * np.exp(-((date.dayofyear - 45) ** 2) / (2 * 20**2))
    weekend = 1.35 if date.dayofweek >= 5 else 1.0
    n_orders = max(1, int(rng.poisson(14 * seasonal * weekend)))

    for _ in range(n_orders):
        category = rng.choice(list(PRODUCTS), p=[0.26, 0.24, 0.18, 0.20, 0.12])
        product, base_price = PRODUCTS[category][rng.integers(len(PRODUCTS[category]))]
        quantity = int(rng.choice([1, 1, 1, 2, 2, 3]))
        discount_pct = float(rng.choice([0, 0, 0, 5, 10, 10, 15, 20, 30]))
        unit_price = round(base_price * rng.normal(1.0, 0.03), 2)
        revenue = round(unit_price * quantity * (1 - discount_pct / 100), 2)
        cost = round(unit_price * quantity * rng.uniform(0.55, 0.75), 2)
        returned = bool(rng.random() < 0.04)

        order_id += 1
        rows.append(
            {
                "order_id": order_id,
                "date": date.date().isoformat(),
                "product": product,
                "category": category,
                "region": rng.choice(REGIONS, p=[0.34, 0.26, 0.18, 0.12, 0.10]),
                "channel": rng.choice(CHANNELS, p=[0.58, 0.42]),
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_pct": discount_pct,
                "revenue": revenue,
                "cost": cost,
                "profit": round(revenue - cost, 2),
                "returned": returned,
            }
        )

df = pd.DataFrame(rows)
df.to_csv("data/sales.csv", index=False)
print(f"Generated {len(df)} orders -> data/sales.csv")
print(df.head())

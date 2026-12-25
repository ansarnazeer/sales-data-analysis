"""Sales data analysis: cleans the data, computes KPIs and saves charts.

Run:  python analysis.py
Charts are saved as SVG files in charts/ so they render on GitHub.
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"figure.figsize": (9, 4.5), "axes.grid": True, "grid.alpha": 0.3})

df = pd.read_csv("data/sales.csv", parse_dates=["date"])

# --- Data quality checks -------------------------------------------------
print(f"Rows: {len(df)}, columns: {list(df.columns)}")
print(f"Missing values:\n{df.isna().sum()}")
print(f"Duplicate order_ids: {df['order_id'].duplicated().sum()}")
print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")

# Returns are excluded from revenue/profit KPIs but reported separately.
sales = df[~df["returned"]].copy()
return_rate = df["returned"].mean() * 100

# --- KPIs ----------------------------------------------------------------
total_revenue = sales["revenue"].sum()
total_profit = sales["profit"].sum()
margin = total_profit / total_revenue * 100
aov = sales["revenue"].mean()

print("\n=== KPIs (excluding returns) ===")
print(f"Total revenue : Rs {total_revenue:,.0f}")
print(f"Total profit  : Rs {total_profit:,.0f}  (margin {margin:.1f}%)")
print(f"Orders        : {len(sales):,}")
print(f"Avg order value: Rs {aov:,.0f}")
print(f"Return rate   : {return_rate:.1f}%")

# --- Breakdowns ----------------------------------------------------------
by_category = (
    sales.groupby("category")
    .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
    .assign(margin_pct=lambda d: d["profit"] / d["revenue"] * 100)
    .sort_values("revenue", ascending=False)
)
print("\n=== By category ===\n", by_category.round(1))

by_region = sales.groupby("region")["revenue"].sum().sort_values(ascending=False)
print("\n=== Revenue by region ===\n", by_region.round(0))

by_channel = sales.groupby("channel").agg(
    revenue=("revenue", "sum"), orders=("order_id", "count"), aov=("revenue", "mean")
)
print("\n=== By channel ===\n", by_channel.round(1))

top_products = (
    sales.groupby("product")["revenue"].sum().sort_values(ascending=False).head(8)
)
print("\n=== Top products by revenue ===\n", top_products.round(0))

monthly = sales.set_index("date").resample("M").agg(
    revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count")
)
print("\n=== Monthly ===\n", monthly.round(0))

discount_impact = sales.groupby("discount_pct").agg(
    orders=("order_id", "count"), avg_revenue=("revenue", "mean"), margin=("profit", lambda s: s.sum())
)
print("\n=== Discount impact ===\n", discount_impact.round(1))

# --- Charts --------------------------------------------------------------
monthly["revenue"].plot(kind="line", marker="o", title="Monthly revenue (2025)")
plt.ylabel("Revenue (Rs)")
plt.tight_layout()
plt.savefig("charts/monthly_revenue.svg")
plt.close()

by_category["revenue"].plot(kind="bar", color="#6366f1", title="Revenue by category")
plt.ylabel("Revenue (Rs)")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig("charts/revenue_by_category.svg")
plt.close()

by_region.plot(kind="bar", color="#10b981", title="Revenue by region")
plt.ylabel("Revenue (Rs)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/revenue_by_region.svg")
plt.close()

top_products.sort_values().plot(kind="barh", color="#f59e0b", title="Top 8 products by revenue")
plt.xlabel("Revenue (Rs)")
plt.tight_layout()
plt.savefig("charts/top_products.svg")
plt.close()

sales.groupby(sales["date"].dt.day_name())["revenue"].sum().reindex(
    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
).plot(kind="bar", color="#ec4899", title="Revenue by day of week")
plt.ylabel("Revenue (Rs)")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig("charts/revenue_by_weekday.svg")
plt.close()

print("\nCharts saved to charts/: monthly_revenue, revenue_by_category, "
      "revenue_by_region, top_products, revenue_by_weekday (.svg)")

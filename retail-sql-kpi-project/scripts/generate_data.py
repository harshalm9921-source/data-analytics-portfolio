"""
Generate a SYNTHETIC retail dataset for practice (not real company data).

Creates 5 CSV files in ../data:
  stores.csv, products.csv, dim_date.csv, sales.csv, inventory_daily.csv

The simulation runs one calendar year (2024) for 5 stores x 40 products.
Each product-store has a stock policy (reorder point, order quantity, lead time),
so some items run out of stock often while others are overstocked.
Some products get heavy discounts, which creates profit leakage.

Run:  python scripts/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- stores
stores = pd.DataFrame({
    "store_id": ["S01", "S02", "S03", "S04", "S05"],
    "store_name": ["Pune Central", "Nashik Road", "Mumbai West", "Nagpur City", "Dhule Market"],
    "city": ["Pune", "Nashik", "Mumbai", "Nagpur", "Dhule"],
    "store_size": ["Large", "Medium", "Large", "Medium", "Small"],
})
store_factor = {"S01": 1.3, "S02": 0.9, "S03": 1.4, "S04": 1.0, "S05": 0.7}

# ---------------------------------------------------------------- products
catalog = {
    "Grocery":       ["Basmati Rice 5kg", "Wheat Atta 10kg", "Toor Dal 1kg", "Sugar 1kg",
                      "Sunflower Oil 1L", "Poha 500g", "Besan 1kg", "Salt 1kg"],
    "Beverages":     ["Tea Powder 500g", "Instant Coffee 100g", "Mango Drink 1L", "Cola 2L",
                      "Packaged Water 1L", "Health Drink 500g", "Lemon Soda 750ml", "Green Tea 25 bags"],
    "Snacks":        ["Potato Chips 100g", "Namkeen Mix 400g", "Cream Biscuits 300g", "Cookies 250g",
                      "Instant Noodles 4-pack", "Chocolate Bar 50g", "Roasted Peanuts 200g", "Rusk 300g"],
    "Personal Care": ["Bath Soap 4-pack", "Shampoo 340ml", "Toothpaste 200g", "Hair Oil 300ml",
                      "Face Wash 100ml", "Body Lotion 400ml", "Deodorant 150ml", "Talcum Powder 300g"],
    "Home Care":     ["Detergent Powder 1kg", "Dishwash Bar 3-pack", "Floor Cleaner 1L", "Toilet Cleaner 500ml",
                      "Liquid Detergent 1L", "Glass Cleaner 500ml", "Mosquito Coil 10s", "Garbage Bags 30s"],
}
price_range = {"Grocery": (40, 650), "Beverages": (20, 450), "Snacks": (10, 120),
               "Personal Care": (60, 400), "Home Care": (30, 300)}
base_margin = {"Grocery": (0.10, 0.18), "Beverages": (0.20, 0.32), "Snacks": (0.25, 0.38),
               "Personal Care": (0.30, 0.42), "Home Care": (0.22, 0.34)}

rows, pid = [], 1
for cat, names in catalog.items():
    for name in names:
        price = round(float(rng.uniform(*price_range[cat])), 0)
        margin = float(rng.uniform(*base_margin[cat]))
        rows.append({
            "product_id": f"P{pid:03d}",
            "product_name": name,
            "category": cat,
            "unit_price": price,
            "unit_cost": round(price * (1 - margin), 2),
        })
        pid += 1
products = pd.DataFrame(rows)
n_prod = len(products)

# behaviour profiles (hidden in the data, found by the SQL analysis)
heavy_discount = set(rng.choice(products.product_id, size=6, replace=False))
remaining = [p for p in products.product_id if p not in heavy_discount]
overstock = set(rng.choice(remaining, size=7, replace=False))
remaining = [p for p in remaining if p not in overstock]
understock = set(rng.choice(remaining, size=7, replace=False))

# ---------------------------------------------------------------- dates
dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")
dim_date = pd.DataFrame({
    "cal_date": dates.strftime("%Y-%m-%d"),
    "year": dates.year,
    "month_num": dates.month,
    "month_name": dates.strftime("%b"),
    "yr_month": dates.strftime("%Y-%m"),
    "quarter": "Q" + dates.quarter.astype(str),
    "day_name": dates.strftime("%a"),
    "is_weekend": (dates.dayofweek >= 5).astype(int),
})
season = np.where(np.isin(dates.month, [10, 11]), 1.35,          # festive season
          np.where(np.isin(dates.month, [4, 5, 6]), 1.10, 1.0))  # summer
weekend = np.where(dates.dayofweek >= 5, 1.2, 1.0)

# ---------------------------------------------------------------- simulation
sales_rows, inv_rows = [], []
for _, s in stores.iterrows():
    sf = store_factor[s.store_id]
    for _, p in products.iterrows():
        base = float(rng.uniform(1.5, 7.0)) * sf
        if p.unit_price > 400:
            base *= 0.5
        lead = int(rng.integers(3, 8))
        daily = base
        if p.product_id in overstock:
            rop, oq = daily * 35, daily * 130
        elif p.product_id in understock:
            rop, oq = daily * 1.5, daily * 6
        else:
            rop, oq = daily * (lead + 3), daily * 21
        rop, oq = int(round(rop)), max(int(round(oq)), 5)
        stock = int(round(rop + oq * 0.5))
        pipeline = {}  # day index -> qty arriving
        for i, d in enumerate(dates):
            opening = stock
            received = pipeline.pop(i, 0)
            stock += received
            demand = rng.poisson(base * season[i] * weekend[i])
            sold = min(demand, stock)
            stock -= sold
            if stock <= rop and not any(k > i for k in pipeline):
                pipeline[i + lead] = oq
            inv_rows.append((d.strftime("%Y-%m-%d"), s.store_id, p.product_id,
                             opening, received, sold, stock))
            if sold > 0:
                if p.product_id in heavy_discount:
                    disc = float(rng.choice([0.20, 0.25, 0.30, 0.35]))
                elif rng.random() < (0.35 if d.month in (10, 11) else 0.12):
                    disc = float(rng.choice([0.05, 0.10, 0.15]))
                else:
                    disc = 0.0
                sales_rows.append((d.strftime("%Y-%m-%d"), s.store_id, p.product_id, sold,
                                   p.unit_price, disc, p.unit_cost))

sales = pd.DataFrame(sales_rows, columns=["sale_date", "store_id", "product_id", "quantity",
                                          "unit_price", "discount_pct", "unit_cost"])
sales.insert(0, "sale_id", np.arange(1, len(sales) + 1))
inventory = pd.DataFrame(inv_rows, columns=["inv_date", "store_id", "product_id", "opening_stock",
                                             "received_qty", "sold_qty", "closing_stock"])

stores.to_csv(OUT / "stores.csv", index=False)
products.to_csv(OUT / "products.csv", index=False)
dim_date.to_csv(OUT / "dim_date.csv", index=False)
sales.to_csv(OUT / "sales.csv", index=False)
inventory.to_csv(OUT / "inventory_daily.csv", index=False)

print(f"stores={len(stores)} products={n_prod} dates={len(dim_date)} "
      f"sales={len(sales)} inventory_rows={len(inventory)}")

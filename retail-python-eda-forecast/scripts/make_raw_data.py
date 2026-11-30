"""
Create a MESSY version of the synthetic retail sales data, so the notebook
has real cleaning work to do. (Synthetic data, not a real company.)

Input : ../retail-sql-kpi-project/data/sales.csv  (clean sales from the SQL project)
Output: data/sales_raw.csv

Problems added on purpose:
  - messy column names
  - three different date formats
  - store codes in mixed case / with spaces
  - prices stored as text like "Rs 512.0"
  - discounts as "10%" text mixed with 0.1 numbers
  - missing quantity, price and store values
  - exact duplicate rows
  - negative quantities and data-entry typos (quantity x100)

Run: python scripts/make_raw_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
HERE = Path(__file__).resolve().parent.parent
src = HERE.parent / "retail-sql-kpi-project" / "data" / "sales.csv"
df = pd.read_csv(src)
n = len(df)

def pick(frac):
    return rng.choice(n, size=int(n * frac), replace=False)

# dates in mixed formats
d = pd.to_datetime(df["sale_date"])
fmt = rng.choice(["iso", "dmy", "dmonY"], size=n, p=[0.7, 0.2, 0.1])
df["sale_date"] = np.where(fmt == "iso", d.dt.strftime("%Y-%m-%d"),
                  np.where(fmt == "dmy", d.dt.strftime("%d/%m/%Y"), d.dt.strftime("%d-%b-%Y")))

# store codes with mixed case / spaces
idx = pick(0.05)
df.loc[idx, "store_id"] = [rng.choice([s.lower(), f" {s} ", f"{s} "]) for s in df.loc[idx, "store_id"]]

# prices as text
df["unit_price"] = df["unit_price"].astype(object)
idx = pick(0.10)
df.loc[idx, "unit_price"] = ["Rs " + str(v) for v in df.loc[idx, "unit_price"]]

# discounts as percentage text
df["discount_pct"] = df["discount_pct"].astype(object)
idx = pick(0.20)
df.loc[idx, "discount_pct"] = [f"{int(round(float(v) * 100))}%" for v in df.loc[idx, "discount_pct"]]

# negative quantities and x100 typos
df.loc[pick(0.002), "quantity"] *= -1
df.loc[pick(0.001), "quantity"] *= 100

# missing values
df["quantity"] = df["quantity"].astype("float")
df.loc[pick(0.005), "quantity"] = np.nan
df.loc[pick(0.005), "unit_price"] = np.nan
df.loc[pick(0.003), "store_id"] = np.nan

# exact duplicates (same sale_id too: double-entered rows)
dups = df.iloc[pick(0.015)]
df = pd.concat([df, dups]).sample(frac=1, random_state=7).reset_index(drop=True)

# messy column names
df = df.rename(columns={
    "sale_id": "Sale ID", "sale_date": "Sale Date", "store_id": " Store ",
    "product_id": "Product_ID", "quantity": "Qty", "unit_price": "Unit Price",
    "discount_pct": "Discount", "unit_cost": "Unit Cost",
})

out = HERE / "data" / "sales_raw.csv"
df.to_csv(out, index=False)
print(f"wrote {out.name}: {len(df):,} rows (clean source had {n:,})")

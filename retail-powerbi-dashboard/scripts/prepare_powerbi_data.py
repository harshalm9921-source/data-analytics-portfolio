"""
Prepare star-schema CSV files for the Power BI dashboard.

Source: ../retail-sql-kpi-project/data/  (synthetic data, same as the SQL project)
Output: data/fact_sales.csv, data/fact_inventory.csv,
        data/dim_product.csv, data/dim_store.csv, data/dim_date.csv

Run: python scripts/prepare_powerbi_data.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
SRC = HERE.parent / "retail-sql-kpi-project" / "data"
OUT = HERE / "data"
OUT.mkdir(exist_ok=True)

sales = pd.read_csv(SRC / "sales.csv")
sales.to_csv(OUT / "fact_sales.csv", index=False)

inv = pd.read_csv(SRC / "inventory_daily.csv")
inv.to_csv(OUT / "fact_inventory.csv", index=False)

pd.read_csv(SRC / "products.csv").to_csv(OUT / "dim_product.csv", index=False)
pd.read_csv(SRC / "stores.csv").to_csv(OUT / "dim_store.csv", index=False)

d = pd.date_range("2024-01-01", "2024-12-31", freq="D")
dim_date = pd.DataFrame({
    "Date": d.strftime("%Y-%m-%d"),
    "Year": d.year,
    "Quarter": "Q" + d.quarter.astype(str),
    "MonthNum": d.month,
    "Month": d.strftime("%b"),
    "MonthYear": d.strftime("%b %Y"),
    "WeekStart": (d - pd.to_timedelta(d.dayofweek, unit="D")).strftime("%Y-%m-%d"),
    "Weekday": d.strftime("%a"),
    "WeekdayNum": d.dayofweek + 1,
    "IsWeekend": ["Weekend" if x >= 5 else "Weekday" for x in d.dayofweek],
    "Season": ["Festive (Oct-Nov)" if m in (10, 11) else "Normal" for m in d.month],
})
dim_date.to_csv(OUT / "dim_date.csv", index=False)

for f in sorted(OUT.glob("*.csv")):
    print(f"{f.name:20s} {sum(1 for _ in open(f)) - 1:>7,} rows")

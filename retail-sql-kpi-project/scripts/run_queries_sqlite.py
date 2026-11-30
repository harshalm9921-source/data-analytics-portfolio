"""
Run every KPI query without installing MySQL.

Loads the CSV files into a local SQLite database (retail_kpi.db),
runs each file in sql/kpis/, prints the result and saves it to outputs/.

Run:  python scripts/run_queries_sqlite.py
Needs: pandas  (pip install pandas)
"""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, KPIS, OUT = ROOT / "data", ROOT / "sql" / "kpis", ROOT / "outputs"
OUT.mkdir(exist_ok=True)

con = sqlite3.connect(ROOT / "retail_kpi.db")
for table in ["stores", "products", "dim_date", "sales", "inventory_daily"]:
    pd.read_csv(DATA / f"{table}.csv").to_sql(table, con, if_exists="replace", index=False)
con.execute("CREATE INDEX IF NOT EXISTS idx_inv ON inventory_daily (store_id, product_id)")
con.execute("CREATE INDEX IF NOT EXISTS idx_sales ON sales (store_id, product_id)")

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
for sql_file in sorted(KPIS.glob("*.sql")):
    result = pd.read_sql_query(sql_file.read_text(encoding="utf-8"), con)
    result.to_csv(OUT / f"{sql_file.stem}.csv", index=False)
    print(f"\n=== {sql_file.name}  ({len(result)} rows) ===")
    print(result.head(12).to_string(index=False))

con.close()
print(f"\nDone. Results saved in {OUT}")

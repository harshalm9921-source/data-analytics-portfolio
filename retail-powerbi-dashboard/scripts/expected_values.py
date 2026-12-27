"""
Calculate the numbers the Power BI measures should show, using pandas and the
same logic as dax/measures.dax. Use the output (expected_values.md) to check
that your DAX is correct.

Run: python scripts/expected_values.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
D = HERE / "data"
s = pd.read_csv(D / "fact_sales.csv", parse_dates=["sale_date"])
inv = pd.read_csv(D / "fact_inventory.csv", parse_dates=["inv_date"])
prod = pd.read_csv(D / "dim_product.csv")
store = pd.read_csv(D / "dim_store.csv")

s = s.merge(prod[["product_id", "product_name", "category"]], on="product_id").merge(store[["store_id", "store_name"]], on="store_id")
s["gross"] = s.quantity * s.unit_price
s["net"] = s.gross * (1 - s.discount_pct)
s["cogs"] = s.quantity * s.unit_cost
s["band"] = np.select([s.discount_pct == 0, s.discount_pct <= 0.10, s.discount_pct <= 0.20],
                      ["1. No discount", "2. 1-10%", "3. 11-20%"], "4. Above 20%")
inv = inv.merge(prod[["product_id", "unit_cost", "product_name"]], on="product_id").merge(store[["store_id", "store_name"]], on="store_id")
inv["value"] = inv.closing_stock * inv.unit_cost

def kpis(x):
    net, cogs, gross = x.net.sum(), x.cogs.sum(), x.gross.sum()
    return pd.Series({"Net Revenue": net, "Gross Profit": net - cogs, "Profit Margin %": (net - cogs) / net * 100,
                      "Units Sold": x.quantity.sum(), "Discount Amount": gross - net,
                      "Discount % of Sales": (gross - net) / gross * 100, "COGS": cogs})

def inv_kpis(i, cogs):
    avg_val = i.groupby("inv_date").value.sum().mean()
    days = i.inv_date.nunique()
    turn = cogs / avg_val
    return avg_val, turn, days / turn, (i.closing_stock == 0).mean() * 100

lines = ["# Expected values: check your Power BI numbers against these", "",
         "Full year 2024, no slicers selected (unless the table says otherwise). Small rounding differences are fine.", ""]

tot = kpis(s)
avg_val, turn, doi, so = inv_kpis(inv, tot["COGS"])
# excess stock value
ps = inv.groupby(["store_id", "product_id"]).agg(avg_stock=("closing_stock", "mean"), avg_sold=("sold_qty", "mean"),
                                                avg_value=("value", "mean"))
dos = ps.avg_stock / ps.avg_sold  # days of supply; only the part above 60 days is excess
excess = (ps.avg_value * (1 - 60 / dos))[dos > 60].sum()
pp = s.groupby("product_id").apply(kpis, include_groups=False)
leak = pp[pp["Profit Margin %"] < 5]

lines += ["## Page 1 & 2 cards (full year)", "", "| Measure | Expected value |", "|---|---|"]
for k, fmt in [("Net Revenue", "₹{:,.0f}"), ("Gross Profit", "₹{:,.0f}"), ("Profit Margin %", "{:.2f}%"),
               ("Units Sold", "{:,.0f}"), ("Discount Amount", "₹{:,.0f}"), ("Discount % of Sales", "{:.1f}%"),
               ("COGS", "₹{:,.0f}")]:
    lines.append(f"| {k} | {fmt.format(tot[k])} |")
lines += [f"| Avg Inventory Value | ₹{avg_val:,.0f} |", f"| Inventory Turnover | {turn:.2f} |",
          f"| Days of Inventory | {doi:.1f} |", f"| Stockout Rate % | {so:.2f}% |",
          f"| Excess Stock Value | ₹{excess:,.0f} |", f"| Leakage Products | {len(leak)} |",
          f"| Discount Lost on Leakage Products | ₹{leak['Discount Amount'].sum():,.0f} |", ""]

# by month
m = s.groupby(s.sale_date.dt.to_period("M")).apply(kpis, include_groups=False)
m["Revenue MoM %"] = m["Net Revenue"].pct_change() * 100
lines += ["## By month", "", "| Month | Net Revenue | Profit Margin % | Revenue MoM % |", "|---|---|---|---|"]
for idx, r in m.iterrows():
    mom = "" if np.isnan(r["Revenue MoM %"]) else f"{r['Revenue MoM %']:.1f}%"
    lines.append(f"| {idx.strftime('%b %Y')} | ₹{r['Net Revenue']:,.0f} | {r['Profit Margin %']:.2f}% | {mom} |")
lines.append("")

# by store
lines += ["## By store", "", "| Store | Net Revenue | Profit Margin % | Inventory Turnover | Stockout Rate % |", "|---|---|---|---|---|"]
for sid, g in s.groupby("store_name"):
    k = kpis(g); i = inv[inv.store_name == sid]
    _, t, _, so_s = inv_kpis(i, k["COGS"])
    lines.append(f"| {sid} | ₹{k['Net Revenue']:,.0f} | {k['Profit Margin %']:.2f}% | {t:.2f} | {so_s:.2f}% |")
lines.append("")

# by category
lines += ["## By category", "", "| Category | Net Revenue | Profit Margin % | Revenue Share % |", "|---|---|---|---|"]
c = s.groupby("category").apply(kpis, include_groups=False).sort_values("Net Revenue", ascending=False)
for cat, r in c.iterrows():
    lines.append(f"| {cat} | ₹{r['Net Revenue']:,.0f} | {r['Profit Margin %']:.2f}% | {r['Net Revenue'] / tot['Net Revenue'] * 100:.1f}% |")
lines.append("")

# by discount band
lines += ["## By Discount Band (calculated column)", "", "| Discount Band | Net Revenue | Profit Margin % |", "|---|---|---|"]
for b, g in s.groupby("band"):
    k = kpis(g)
    lines.append(f"| {b} | ₹{k['Net Revenue']:,.0f} | {k['Profit Margin %']:.2f}% |")
lines.append("")

# leakage products
lines += ["## Leakage products (Profit Margin % below 5%)", "", "| Product | Profit Margin % | Discount Amount |", "|---|---|---|"]
for pid, r in leak.sort_values("Profit Margin %").iterrows():
    name = prod.set_index("product_id").loc[pid, "product_name"]
    lines.append(f"| {name} | {r['Profit Margin %']:.2f}% | ₹{r['Discount Amount']:,.0f} |")
lines.append("")

# top stockout products and slow movers
pi = inv.groupby("product_name").agg(so=("closing_stock", lambda x: (x == 0).mean() * 100))
lines += ["## Top 5 products by Stockout Rate %", "", "| Product | Stockout Rate % |", "|---|---|"]
for n, r in pi.sort_values("so", ascending=False).head(5).iterrows():
    lines.append(f"| {n} | {r.so:.2f}% |")
lines.append("")
pc = s.groupby("product_name").cogs.sum()
pv = inv.groupby(["product_name", "inv_date"]).value.sum().groupby("product_name").mean()
pt = (pc / pv).sort_values()
lines += ["## Slow-moving products (Inventory Turnover below 6)", "", "| Product | Inventory Turnover | Days of Inventory |", "|---|---|---|"]
for n, t in pt[pt < 6].items():
    lines.append(f"| {n} | {t:.2f} | {366 / t:.1f} |")

(HERE / "expected_values.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

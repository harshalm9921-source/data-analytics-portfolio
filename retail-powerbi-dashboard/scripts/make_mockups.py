"""
Draw the planned layout of the 3 dashboard pages (design mockups) with matplotlib,
using the real numbers. These are NOT Power BI screenshots: they show what to build.

Run: python scripts/make_mockups.py   -> design/page1_*.png, page2_*.png, page3_*.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent.parent
D, OUT = HERE / "data", HERE / "design"
OUT.mkdir(exist_ok=True)
TEAL, TEAL2, SAND, ORANGE, RED, INK, GREY, BG = "#0B3B3C", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51", "#1F2933", "#52606D", "#F4F7F7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#C9D3D3",
                     "axes.spines.top": False, "axes.spines.right": False})

s = pd.read_csv(D / "fact_sales.csv", parse_dates=["sale_date"])
inv = pd.read_csv(D / "fact_inventory.csv", parse_dates=["inv_date"])
prod = pd.read_csv(D / "dim_product.csv")
store = pd.read_csv(D / "dim_store.csv")
s = s.merge(prod[["product_id", "product_name", "category"]], on="product_id").merge(store[["store_id", "store_name"]], on="store_id")
s["gross"] = s.quantity * s.unit_price
s["net"] = s.gross * (1 - s.discount_pct)
s["cogs"] = s.quantity * s.unit_cost
s["gp"] = s.net - s.cogs
inv = inv.merge(prod[["product_id", "unit_cost", "product_name"]], on="product_id").merge(store[["store_id", "store_name"]], on="store_id")
inv["value"] = inv.closing_stock * inv.unit_cost

def lakh(v):
    return f"₹{v / 1e7:.2f} Cr" if v >= 1e7 else f"₹{v / 1e5:.1f} L"

def page(title, subtitle):
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    fig.text(0.02, 0.955, title, fontsize=20, fontweight="bold", color=TEAL)
    fig.text(0.02, 0.925, subtitle, fontsize=10, color=GREY)
    fig.text(0.98, 0.012, "DESIGN MOCKUP (drawn in Python) – build this layout in Power BI", fontsize=9, color=RED, ha="right")
    return fig

def slicers(fig, names):
    x = 0.55
    for n in names:
        fig.patches.append(FancyBboxPatch((x, 0.915), 0.13, 0.045, boxstyle="round,pad=0.003,rounding_size=0.008",
                                          transform=fig.transFigure, fc="white", ec="#C9D3D3"))
        fig.text(x + 0.008, 0.931, f"{n}  ▾", fontsize=10, color=INK)
        x += 0.145

def cards(fig, items, y=0.77, h=0.12):
    n = len(items); w = (0.96 - 0.012 * (n - 1)) / n
    for i, (label, value) in enumerate(items):
        x = 0.02 + i * (w + 0.012)
        fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.002,rounding_size=0.01",
                                          transform=fig.transFigure, fc="white", ec="#DDE5E5"))
        fig.text(x + w / 2, y + h * 0.52, value, fontsize=22, fontweight="bold", color=TEAL, ha="center")
        fig.text(x + w / 2, y + h * 0.18, label, fontsize=10, color=GREY, ha="center")

def panel(fig, rect, title):
    ax = fig.add_axes(rect)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", color=INK, pad=8)
    return ax

# ---------------------------------------------------------------- page 1
net, gp = s.net.sum(), s.gp.sum()
fig = page("Retail Sales & Profit Overview", "5 stores · 40 products · Jan–Dec 2024 (synthetic data)")
slicers(fig, ["Store", "Category", "Month"])
cards(fig, [("Net Revenue", lakh(net)), ("Gross Profit", lakh(gp)), ("Profit Margin %", f"{gp / net * 100:.2f}%"),
            ("Units Sold", f"{s.quantity.sum() / 1e5:.2f} L"), ("Discount Amount", lakh(s.gross.sum() - net))])

m = s.groupby(s.sale_date.dt.to_period("M")).agg(net=("net", "sum"), gp=("gp", "sum"))
ax = panel(fig, [0.04, 0.40, 0.52, 0.30], "Net Revenue (columns) and Profit Margin % (line) by month")
labels = [p.strftime("%b") for p in m.index]
ax.bar(labels, m.net / 1e5, color=[SAND if l in ("Oct", "Nov") else TEAL2 for l in labels])
ax.set_ylabel("₹ lakh")
ax2 = ax.twinx(); ax2.plot(labels, m.gp / m.net * 100, color=RED, marker="o"); ax2.set_ylim(20, 26)
ax2.set_ylabel("Margin %", color=RED); ax2.spines["top"].set_visible(False)

c = s.groupby("category").agg(net=("net", "sum"), gp=("gp", "sum")).sort_values("net")
ax = panel(fig, [0.64, 0.40, 0.33, 0.30], "Net Revenue by Category (label = margin %)")
ax.barh(c.index, c.net / 1e5, color=TEAL2)
for i, (v, mg) in enumerate(zip(c.net / 1e5, c.gp / c.net * 100)):
    ax.text(v + 2, i, f"{mg:.1f}%", va="center", fontsize=9, color=INK)
ax.set_xlabel("₹ lakh"); ax.set_xlim(0, c.net.max() / 1e5 * 1.18)

st = s.groupby("store_name").agg(net=("net", "sum")).sort_values("net", ascending=False)
ax = panel(fig, [0.04, 0.06, 0.40, 0.26], "Net Revenue by Store")
ax.bar(st.index, st.net / 1e5, color=TEAL); ax.set_ylabel("₹ lakh")

mx = s.groupby(["category", "store_name"]).apply(lambda g: g.gp.sum() / g.net.sum() * 100, include_groups=False).unstack()
ax = panel(fig, [0.53, 0.06, 0.44, 0.26], "Matrix: Profit Margin % by Category × Store (conditional colours)")
ax.imshow(mx.values, cmap="RdYlGn", aspect="auto", vmin=10, vmax=36)
ax.set_xticks(range(len(mx.columns)), mx.columns, fontsize=8); ax.set_yticks(range(len(mx.index)), mx.index, fontsize=8)
for i in range(mx.shape[0]):
    for j in range(mx.shape[1]):
        ax.text(j, i, f"{mx.values[i, j]:.1f}%", ha="center", va="center", fontsize=8)
ax.grid(False)
fig.savefig(OUT / "page1_sales_profit_overview.png", dpi=110, facecolor=BG); plt.close(fig)

# ---------------------------------------------------------------- page 2
cogs = s.cogs.sum()
avg_val = inv.groupby("inv_date").value.sum().mean()
turn = cogs / avg_val
ps = inv.groupby(["store_id", "product_id"]).agg(a=("closing_stock", "mean"), b=("sold_qty", "mean"), v=("value", "mean"))
dos = ps.a / ps.b  # days of supply; only the part above 60 days is excess
excess = (ps.v * (1 - 60 / dos))[dos > 60].sum()
fig = page("Inventory & Stockouts", "Is stock too high (slow moving) or too low (out of stock)?")
slicers(fig, ["Store", "Category", "Month"])
cards(fig, [("Avg Inventory Value", lakh(avg_val)), ("Inventory Turnover", f"{turn:.2f}x"),
            ("Days of Inventory", f"{366 / turn:.1f}"), ("Stockout Rate %", f"{(inv.closing_stock == 0).mean() * 100:.2f}%"),
            ("Excess Stock Value", lakh(excess))])

so = inv.groupby("store_name").closing_stock.apply(lambda x: (x == 0).mean() * 100).sort_values()
ax = panel(fig, [0.06, 0.40, 0.30, 0.30], "Stockout Rate % by Store")
ax.barh(so.index, so.values, color=[RED if v > 8 else ORANGE for v in so.values])
for i, v in enumerate(so.values):
    ax.text(v + 0.1, i, f"{v:.2f}%", va="center", fontsize=9)
ax.set_xlim(0, so.max() * 1.2)

pc = s.groupby("product_id").cogs.sum()
pv = inv.groupby(["product_id", "inv_date"]).value.sum().groupby("product_id").mean()
pso = inv.groupby("product_id").closing_stock.apply(lambda x: (x == 0).mean() * 100)
pdf = pd.DataFrame({"turn": pc / pv, "so": pso}).join(prod.set_index("product_id"))
ax = panel(fig, [0.42, 0.40, 0.55, 0.30], "Scatter: Days of Inventory vs Stockout Rate % (one dot = product)")
pdf["doi"] = 366 / pdf.turn
col = np.where(pdf.turn < 6, SAND, np.where(pdf.so > 30, RED, TEAL2))
ax.scatter(pdf.doi, pdf.so, c=col, s=60, edgecolor="white")
ax.set_xlabel("Days of Inventory"); ax.set_ylabel("Stockout Rate %")
ax.text(70, 12, "Slow moving\n(overstocked)", fontsize=9, color="#9A7B1C")
ax.text(6, 40, "Often out of stock\n(understocked)", fontsize=9, color=RED)
ax.text(16, 8, "Healthy", fontsize=9, color=TEAL2)

slow = pdf[pdf.turn < 6].sort_values("turn")
ax = panel(fig, [0.04, 0.05, 0.44, 0.27], "Table: Slow-moving products (turnover below 6)")
ax.axis("off")
tbl = ax.table(cellText=[[r.product_name, f"{r.turn:.2f}", f"{366 / r.turn:.0f}"] for r in slow.itertuples()],
               colLabels=["Product", "Inventory Turnover", "Days of Inventory"], loc="upper center", cellLoc="left")
tbl.auto_set_font_size(False); tbl.set_fontsize(9); tbl.scale(1, 1.35)

top_so = pdf.sort_values("so", ascending=False).head(7)
ax = panel(fig, [0.53, 0.05, 0.44, 0.27], "Table: Products most often out of stock")
ax.axis("off")
tbl = ax.table(cellText=[[r.product_name, r.category, f"{r.so:.1f}%"] for r in top_so.itertuples()],
               colLabels=["Product", "Category", "Stockout Rate %"], loc="upper center", cellLoc="left")
tbl.auto_set_font_size(False); tbl.set_fontsize(9); tbl.scale(1, 1.35)
fig.savefig(OUT / "page2_inventory_stockouts.png", dpi=110, facecolor=BG); plt.close(fig)

# ---------------------------------------------------------------- page 3
s["band"] = np.select([s.discount_pct == 0, s.discount_pct <= 0.10, s.discount_pct <= 0.20],
                      ["1. No discount", "2. 1-10%", "3. 11-20%"], "4. Above 20%")
pp = s.groupby("product_name").agg(net=("net", "sum"), gp=("gp", "sum"), gross=("gross", "sum"))
pp["margin"] = pp.gp / pp.net * 100; pp["disc"] = pp.gross - pp.net
leak = pp[pp.margin < 5].sort_values("margin")
fig = page("Discounts & Profit Leakage", "Which discounts and products are eating profit?")
slicers(fig, ["Store", "Category", "Month"])
cards(fig, [("Discount Amount", lakh(s.gross.sum() - s.net.sum())),
            ("Discount % of Sales", f"{(s.gross.sum() - s.net.sum()) / s.gross.sum() * 100:.1f}%"),
            ("Leakage Products", f"{len(leak)}"), ("Discount Lost on Leakage Products", lakh(leak.disc.sum()))])

b = s.groupby("band").agg(net=("net", "sum"), gp=("gp", "sum"))
ax = panel(fig, [0.05, 0.40, 0.40, 0.30], "Profit Margin % by Discount Band")
mg = b.gp / b.net * 100
ax.bar([x[3:] for x in b.index], mg, color=[TEAL2, TEAL2, ORANGE, RED])
for i, v in enumerate(mg):
    ax.text(i, max(v, 0) + 0.6, f"{v:.1f}%", ha="center", fontsize=10)
ax.axhline(0, color=INK, linewidth=0.8); ax.set_ylim(-2, 30)

md = s.groupby(s.sale_date.dt.to_period("M")).agg(g=("gross", "sum"), n=("net", "sum"))
ax = panel(fig, [0.52, 0.40, 0.45, 0.30], "Discount % of Sales by month")
ax.plot([p.strftime("%b") for p in md.index], (md.g - md.n) / md.g * 100, color=ORANGE, marker="o")
ax.set_ylabel("%")

ax = panel(fig, [0.04, 0.05, 0.92, 0.27], "Table: Leakage products (Profit Margin % below 5%)")
ax.axis("off")
tbl = ax.table(cellText=[[n, f"{r.margin:.2f}%", lakh(r.net), lakh(r.disc)] for n, r in leak.iterrows()],
               colLabels=["Product", "Profit Margin %", "Net Revenue", "Discount Amount"], loc="upper center", cellLoc="left")
tbl.auto_set_font_size(False); tbl.set_fontsize(10); tbl.scale(1, 1.5)
fig.savefig(OUT / "page3_discounts_leakage.png", dpi=110, facecolor=BG); plt.close(fig)
print("saved:", sorted(p.name for p in OUT.glob("*.png")))

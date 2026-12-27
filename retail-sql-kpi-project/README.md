# Retail Sales, Profitability & Inventory KPIs (SQL)

SQL project that measures three core retail KPIs (**profit margin**, **inventory turnover** and **stockout rate**) for a 5-store retail chain over one year, and uses them to find profit leakage, excess stock and stockouts.

**Tools:** MySQL 8 (CTEs, window functions, CASE, joins), Python (data generation and a SQLite runner)

> **About the data:** the dataset is **synthetic**. It was generated with `scripts/generate_data.py` for practice and is not real company data. The script is seeded, so it gives the same data every time.

---

## Business questions

1. How profitable is the business, and how does profit margin change month to month and by category?
2. Which products lose money, and how much profit is lost to discounts?
3. Do bigger discounts actually sell more units?
4. Which products move slowly (low inventory turnover) and lock up cash in stock?
5. Which stores and products run out of stock most often?

## Data model (star schema)

| Table | Rows | Description |
|---|---|---|
| `stores` | 5 | Store master: name, city, size |
| `products` | 40 | Product master: category, list price, unit cost |
| `dim_date` | 366 | Calendar for 2024: month, quarter, weekday |
| `sales` | 66,242 | Units sold per product, store and day, with discount |
| `inventory_daily` | 73,200 | Daily opening stock, received, sold and closing stock |

`sales` and `inventory_daily` are fact tables. They join to `stores`, `products` and `dim_date`.

## KPI definitions

| KPI | Formula |
|---|---|
| Net revenue | quantity × unit price × (1 − discount) |
| COGS | quantity × unit cost |
| **Profit margin %** | (net revenue − COGS) ÷ net revenue × 100 |
| **Inventory turnover** | COGS ÷ average inventory value (average daily closing stock × unit cost) |
| Days of inventory | 366 ÷ inventory turnover |
| **Stockout rate %** | product-days with closing stock = 0 ÷ total product-days × 100 |
| Days of supply | average stock units ÷ average units sold per day |

## Queries

| File | What it answers | SQL used |
|---|---|---|
| `01_overall_kpis.sql` | Revenue, COGS, gross profit, margin | CTE, aggregates |
| `02_monthly_profit_margin.sql` | Monthly margin and month-on-month change | CTE, `LAG()` |
| `03_category_profit_margin.sql` | Margin and revenue share by category | `RANK()`, `SUM() OVER ()` |
| `04_product_profit_leakage.sql` | Products with margin below 5% | CTE, filter on calculated margin |
| `05_discount_effectiveness.sql` | Units and margin by discount band | `CASE` banding |
| `06_inventory_turnover_by_product.sql` | Turnover, days of inventory, slow/fast flag | multi-step CTEs, `RANK()` |
| `07_stockout_rate_by_store.sql` | Stockout rate per store | conditional aggregation |
| `08_stockout_rate_by_product.sql` | Top 10 products by stockout rate | CTE, `LIMIT` |
| `09_excess_inventory.sql` | Product-stores with more than 60 days of stock | `NULLIF`, CTE |
| `10_store_scorecard.sql` | All three KPIs per store | multiple CTEs joined |

Results for every query are in `outputs/`.

## Key findings

**Profitability**
- Net revenue was ₹6.26 crore with a **23.58% profit margin**. Discounts cost ₹24.6 lakh.
- October revenue grew **30.8%** (festive season), but margin dropped from 23.83% to **22.44%** because more items were sold on discount.
- **Personal Care** has the best margin (34.70%). **Grocery** has the lowest (14.08%), even though it brings 26% of revenue.

**Profit leakage**
- **5 products** have a margin below 5%. Two of them (Glass Cleaner, Floor Cleaner) **lose money**. All 5 average about 27% discount.
- Sales with **more than 20% discount made a loss** (−0.16% margin), and they did **not** sell more units per line (4.79 vs 4.98 without discount). These discounts cut profit without increasing volume.

**Inventory**
- **7 of 40 products are slow moving** (turnover about 4.3–4.6, roughly 80–85 days of stock), while the rest turn about 31 times a year.
- 35 product-store pairs hold more than 60 days of stock, worth about **₹21.3 lakh** in total. About **₹5.7 lakh** of that is above the 60-day level.
- Overall **stockout rate is 7.57%**. **Pune Central (8.80%)** and **Nagpur City (8.76%)** are the worst stores.
- 7 products (Salt, Instant Coffee, Sunflower Oil, Hair Oil, Dishwash Bar, Packaged Water, Cola) are out of stock **35–47% of days**.

## Recommendations

1. Cap discounts at 20% on the 5 leakage products, and review the deep-discount promotions.
2. Reduce order quantities for the 7 slow-moving products to free up cash.
3. Raise the reorder point and order quantity for the 7 frequently out-of-stock products, starting with Pune Central and Nagpur City.
4. Plan festive-season discounts so the extra revenue does not come at the cost of margin.

## How to run

**Option A: MySQL 8 (Workbench or command line)**
1. Run `sql/01_schema.sql` to create the database and tables.
2. Edit the file paths in `sql/02_load_data.sql`, then run it. (Or use Workbench's *Table Data Import Wizard* for each CSV.)
3. Run `USE retail_kpi;`, then any file in `sql/kpis/`.

**Option B: no MySQL needed**
```bash
pip install pandas
python scripts/run_queries_sqlite.py
```
This loads the CSVs into SQLite, runs all 10 queries, and saves the results to `outputs/`.

**Regenerate the data (optional)**
```bash
pip install pandas numpy
python scripts/generate_data.py
```

## Project structure

```
retail-sql-kpi-project/
├── data/                  # 5 CSV files (synthetic)
├── sql/
│   ├── 01_schema.sql
│   ├── 02_load_data.sql
│   └── kpis/              # 10 KPI queries
├── outputs/               # query results as CSV
├── scripts/
│   ├── generate_data.py
│   └── run_queries_sqlite.py
└── README.md
```

---
**Author:** Harshal More · Data Analyst · [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)

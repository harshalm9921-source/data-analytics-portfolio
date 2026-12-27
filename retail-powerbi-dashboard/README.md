# Retail Sales, Profitability & Inventory Dashboard (Power BI)

A 3-page Power BI dashboard for a 5-store retail chain (40 products, 2024). It tracks sales and profit, inventory health and stockouts, and the profit lost to discounts.

**Tools:** Power BI Desktop, Power Query, DAX (27 measures + 1 calculated column), star-schema data model

> **About the data:** synthetic data made for practice, not real company data. It is the same dataset as my [SQL KPI project](../retail-sql-kpi-project/), so the numbers can be cross-checked.

---

## Data model (star schema)

| Table | Type | Rows | Key columns |
|---|---|---|---|
| `fact_sales` | Fact | 66,242 | sale_date, store_id, product_id, quantity, unit_price, discount_pct, unit_cost |
| `fact_inventory` | Fact | 73,200 | inv_date, store_id, product_id, closing_stock, sold_qty |
| `dim_date` | Dimension (marked as date table) | 366 | Date, Month, MonthYear, Weekday, Season |
| `dim_product` | Dimension | 40 | product_id, product_name, category, unit_cost |
| `dim_store` | Dimension | 5 | store_id, store_name, city |

Both fact tables link to all three dimensions (many-to-one, single direction), so one slicer filters sales and inventory together.

## DAX measures

All formulas are in [`dax/measures.dax`](dax/measures.dax), with comments.

| Group | Measures |
|---|---|
| Sales & profit | Net Revenue (`SUMX`), Gross Sales, Discount Amount, Discount % of Sales, COGS, Gross Profit, Profit Margin % (`DIVIDE`), Units Sold |
| Time intelligence | Net Revenue PM (`DATEADD`), Revenue MoM %, Profit Margin PM, Margin Change vs PM, Net Revenue YTD (`TOTALYTD`) |
| Ranking & share | Revenue Share % (`ALLSELECTED`), Product Revenue Rank (`RANKX`) |
| Profit leakage | Leakage Products, Discount Lost on Leakage Products (`FILTER` over products with margin below 5%) |
| Inventory | Avg Inventory Value (`AVERAGEX` over days), Inventory Turnover, Days of Inventory, Movement Flag (`SWITCH`), Days of Supply, Excess Stock Value (`CROSSJOIN` of store × product) |
| Stockouts | Product-Days, Stockout Days, Stockout Rate % |
| Calculated column | Discount Band (`SWITCH(TRUE())`) |

## Dashboard pages

| Page | Questions it answers |
|---|---|
| **1. Sales Overview** | How much did we sell and earn? How does margin move by month, category and store? |
| **2. Inventory & Stockouts** | Which products are overstocked (slow moving) and which run out most often? |
| **3. Discounts & Leakage** | Do discounts pay off? Which products lose money because of discounts? |

![Sales Overview](screenshots/page1_sales_overview.png)

![Inventory & Stockouts](screenshots/page2_inventory_stockouts.png)

![Discounts & Leakage](screenshots/page3_discounts_leakage.png)

**Open it yourself:** download [`retail_dashboard.pbix`](retail_dashboard.pbix) for Power BI Desktop (the data is inside), or view all pages in [`dashboard.pdf`](dashboard.pdf).

## Key insights

- **Net revenue ₹6.26 crore, profit margin 23.58%.** October revenue grew 30.8%, but margin fell to 22.44% because of festive discounting.
- **Personal Care** has the best margin (34.70%). **Grocery** has the lowest (14.08%) while bringing 26% of revenue.
- **Sales with more than 20% discount make a loss** (−0.16% margin). 5 products have a margin below 5%, and ₹7.3 lakh of discount went to them.
- **Inventory turnover is 15.39x** a year (about 24 days of stock). But 7 products are slow moving (about 80–85 days of stock), and the stock held above 60 days of supply is worth about ₹5.7 lakh.
- **Stockout rate is 7.57%.** Pune Central (8.80%) and Nagpur City (8.76%) are the worst stores. 7 products are out of stock on 35–47% of days.

## Check the numbers

[`expected_values.md`](expected_values.md) lists what every main measure should show (made with `scripts/expected_values.py`, using the same logic in pandas). The numbers match the SQL project results.

## Files

```
retail-powerbi-dashboard/
├── retail_dashboard.pbix    # the Power BI report (data included)
├── dashboard.pdf            # all 3 pages as PDF
├── screenshots/             # dashboard screenshots
├── data/                    # 5 star-schema CSV files
├── dax/measures.dax         # all DAX measures + calculated column
├── theme/retail_theme.json  # Power BI colour theme
├── design/                  # planned page layouts (mockups)
├── expected_values.md       # numbers to check the DAX against
└── scripts/                 # data prep, expected values, mockups (Python)
```

---
**Author:** Harshal More · Data Analyst · [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)

# Retail Sales: Data Cleaning, EDA & Demand Forecasting (Python)

A Python + Pandas project that cleans a messy year of retail sales data, explores it with charts, and builds a weekly demand forecast for stock planning (5 stores, 40 products, 2024).

**Tools:** Python, Pandas, NumPy, Matplotlib, Seaborn, scikit-learn, Jupyter

> **About the data:** synthetic data made for practice, not real company data. It is the same dataset as my [SQL KPI project](../retail-sql-kpi-project/). `scripts/make_raw_data.py` added the data-quality problems on purpose, so the cleaning steps have real work to do.

**Main notebook:** [`retail_cleaning_eda_forecast.ipynb`](retail_cleaning_eda_forecast.ipynb)

---

## 1. Data cleaning

| Problem in the raw file | Fix |
|---|---|
| Messy column names (`" Store "`, `Product_ID`, `Qty`) | Standard lower-case names |
| 3 date formats (`2024-01-05`, `05/01/2024`, `05-Jan-2024`) | Each format parsed separately: 0 dates left unreadable |
| Store codes like `s01`, `" S01 "` | Trimmed and upper-cased |
| Prices stored as text (`Rs 512.0`) | Text removed, converted to numbers |
| Discounts as `10%` text mixed with `0.1` | Converted to one decimal format |
| 329 missing prices | Filled from the product master |
| 993 duplicate rows | Removed |
| 198 rows with no store, 330 with no quantity | Removed |
| 131 negative quantities | Removed |
| 65 typing errors (e.g. 6 entered as 600) | Removed: quantity more than 10× the product's median |

**67,235 raw rows → 65,518 clean rows** (2.6% removed). All 6 quality checks pass. The clean file is `outputs/sales_clean.csv`.

## 2. EDA: key findings

| | |
|---|---|
| ![Monthly](outputs/charts/01_monthly_revenue_margin.png) | ![Discounts](outputs/charts/05_discount_effect.png) |

- Net revenue **₹6.20 crore**, profit margin **23.58%**, 3.26 lakh units.
- **Festive season:** October and November sell about 25% more than a normal month, but margin drops to **22.47% / 22.16%** (from about 23.9%) because of heavier discounting.
- **Personal Care** is the largest and most profitable category (34.70% margin). **Grocery** is second in revenue but has the lowest margin (14.08%).
- **Weekends** sell **19.5% more units** per day than weekdays.
- **Mumbai West and Pune Central** bring 52% of revenue and have the best margins.
- **Discounts above 20%** sell *fewer* units per sale (4.79 vs 4.98 with no discount) and make a small loss (−0.18% margin).

## 3. Demand forecast (weekly units per product)

Test period: the last 8 weeks (4 Nov – 29 Dec 2024). Each method forecasts one week ahead using only earlier weeks.

![Forecast vs actual](outputs/charts/07_forecast_vs_actual.png)

| Method | WAPE % (lower is better) |
|---|---|
| **Seasonal moving average** | **7.50** |
| Random forest (on seasonally adjusted units) | 7.62 |
| Naive (next week = last week) | 11.44 |
| 4-week moving average | 13.11 |

- A plain 4-week average kept forecasting festive-level sales into December. Adjusting for the **festive factor** (festive weeks sell 1.26× normal, learned from training weeks only) cut the error to **7.50%**.
- The random forest was no more accurate, so the simpler seasonal moving average was chosen. It is easier to explain and to update every week.
- The hardest products to forecast are mostly the ones that often **run out of stock**. When shelves are empty, sales understate real demand.
- **Next 4 weeks (30 Dec – 26 Jan):** about 23,000 units across all products. See `outputs/forecast_next_4_weeks.csv`.

## How to run

```bash
pip install -r requirements.txt
jupyter notebook retail_cleaning_eda_forecast.ipynb
```
Run all cells from the top. To recreate the messy raw file: `python scripts/make_raw_data.py` (needs the SQL project folder next to this one).

## Project structure

```
retail-python-eda-forecast/
├── retail_cleaning_eda_forecast.ipynb   # main notebook (cleaning, EDA, forecast)
├── data/
│   ├── sales_raw.csv                    # messy raw sales (synthetic)
│   ├── products.csv
│   └── stores.csv
├── outputs/
│   ├── sales_clean.csv
│   ├── forecast_next_4_weeks.csv
│   └── charts/                          # 7 charts as PNG
├── scripts/make_raw_data.py
└── requirements.txt
```

---
**Author:** Harshal More · Data Analyst · [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)

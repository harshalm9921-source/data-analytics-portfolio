# Harshal More – Data Analyst Portfolio

I use SQL, Python and Power BI to answer business questions about sales, profit and stock. My background is in finance (MBA) and computer applications (BCA).

- **Looking for:** entry-level Data Analyst, MIS Executive or Inventory / Operations Analyst roles
- **Location:** open to jobs anywhere in India (based in Dhule, Maharashtra)
- **Contact:** [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)

## What I found

One year of sales and stock data for a 5-store retail chain: 66,000+ sales rows and 73,000+ daily stock rows. This retail data is synthetic (made for practice), not from a real company.

| Question | Answer | What I would do |
|---|---|---|
| Do big discounts pay off? | No. Sales with more than 20% off made a small loss (−0.16% margin) and sold fewer units per sale (4.79 vs 4.98) | Cap discounts at 20% on the 5 products with a margin below 5% |
| Where are sales being lost? | 7 products are out of stock on 35–47% of days | Raise their reorder points, starting with the Pune and Nagpur stores |
| How much should we order next week? | My forecast has a 7.5% error, against 13.1% for a simple 4-week average | Use the seasonal forecast for weekly ordering |

![Discounts above 20% do not sell more units and make no profit](retail-python-eda-forecast/outputs/charts/05_discount_effect.png)

## Projects

### 1. [Retail KPI analysis](retail-sql-kpi-project/) – SQL
10 MySQL queries for profit margin, inventory turnover and stockout rate, using CTEs, window functions and a star schema.

### 2. [Data cleaning, EDA and demand forecast](retail-python-eda-forecast/) – Python
Cleans 67,235 messy rows (mixed date formats, duplicates, missing values), explores the trends, and compares four forecast methods, including a random forest. The simplest accurate method won.

![Forecast compared with actual weekly sales](retail-python-eda-forecast/outputs/charts/07_forecast_vs_actual.png)

### 3. [Sales and inventory dashboard](retail-powerbi-dashboard/) – Power BI
A 3-page dashboard with a star-schema data model and 27 DAX measures. The `.pbix` file is included.

![Inventory and stockouts page of the Power BI dashboard](retail-powerbi-dashboard/screenshots/page2_inventory_stockouts.png)

### 4. [Credit card default risk](credit-default-ml/) – Machine Learning
Compares three models on 30,000 real customers. The riskiest 20% of customers include 50% of all defaulters. Sex, age, marriage and education are left out of the model.

![Default rate by risk group](credit-default-ml/charts/03_default_by_risk_group.png)

### 5. [UPI payments report](upi-excel-report/) – Excel
A monthly report on 32 months of real NPCI data, with a month picker, growth formulas and charts. Growth is slowing: 31.9% in April to November 2025, and 22.8% in the same months of 2026.

![UPI payments dashboard in Excel](upi-excel-report/dashboard.png)

### Other: [Bus reservation system](python-bus-reservation/) – Python
A small console app I built to practise classes, file handling and input checks.

## Skills and where to see them

| Skill | Proof |
|---|---|
| SQL: CTEs, `LAG`, `RANK`, joins | [KPI queries](retail-sql-kpi-project/sql/kpis/) |
| Python: Pandas, Matplotlib, Seaborn, scikit-learn | [Notebook](retail-python-eda-forecast/retail_cleaning_eda_forecast.ipynb) |
| Excel: `SUMIFS`, `INDEX`/`MATCH`, drop-down lists, charts | [Workbook](upi-excel-report/) |
| Machine learning: classification, cross-validation | [Notebook](credit-default-ml/credit_default_ml.ipynb) |
| Power BI, data modelling and DAX | [Dashboard](retail-powerbi-dashboard/) and [measures](retail-powerbi-dashboard/dax/measures.dax) |

## Education and courses

- MBA Finance, Yashwantrao Chavan Maharashtra Open University (2025)
- BCA, Tilak Maharashtra Vidyapeeth (2023)
- Advanced Certification in Data Science and Data Analytics (in progress, Machine Learning completed)
- Coursera: Google data foundations; Microsoft Excel and Copilot (2026)

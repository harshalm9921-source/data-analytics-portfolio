# UPI Payments Report (Excel)

A monthly report on UPI payments in India, April 2024 to November 2026, made in Excel with real NPCI data.

**File:** [`UPI_Payments_Report.xlsx`](UPI_Payments_Report.xlsx)

![UPI Payments Report dashboard](dashboard.png)

## What I found

- **Growth is strong but slowing.** April to November payments grew 31.9% in 2025 and 22.8% in 2026.
- **Payments are getting smaller.** The average payment fell from ₹1,477 (April 2024) to ₹1,260 (November 2026).
- **Two apps lead the market.** PhonePe and Google Pay handled 76% of all payments in November 2026.
- **Shops and bills are 63% of payments but only 31% of the money.** Most of the money moves between people.

## Sheets

| Sheet | What it does |
|---|---|
| Dashboard | Pick a month in the yellow cell and the numbers change. Four charts and four findings |
| Monthly Data | 32 months of NPCI data, with average payment, monthly growth and yearly growth |
| Yearly Summary | Financial years, and a fair April to November comparison because 2026-27 is not finished |
| Apps and Payment Type | Share of each app, and shops against person-to-person payments |
| Notes and Checks | Sources, definitions, and 6 checks against published totals |

**Excel used:** `SUMIFS`, `COUNTIF`, `INDEX` + `MATCH`, `IF`, `EOMONTH`, `TEXT`, drop-down list (data validation), conditional formatting, charts.

## Data

All figures are from the National Payments Corporation of India (NPCI). I could not download NPCI's page automatically, so I used pages that republish its numbers. They are listed in the *Notes and Checks* sheet. The yearly totals match the Government of India (PIB) figures for 2025-26. Collected on 27 December 2026.

---
**Author:** Harshal More · Data Analyst · [LinkedIn](https://www.linkedin.com/in/harshal-more-data-analyst/)

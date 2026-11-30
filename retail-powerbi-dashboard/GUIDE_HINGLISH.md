# Power BI Dashboard: Step-by-Step Guide (Hinglish)

**Project:** Retail Sales, Profitability & Inventory Dashboard
**Time:** 45–60 minute
**Aapko chahiye:** Power BI Desktop (installed hai) aur ye folder

> Har step ke baad **Ctrl + S** dabake save karte rahiye.

---

## Step 0: Folder taiyaar karein

1. Zip file ko unzip karein.
2. Folder ko yahan rakhein: `C:\PowerBI\retail-powerbi-dashboard`
3. Folder ke andar ye hona chahiye:
   - `data` → 5 CSV files
   - `dax\measures.dax` → saare DAX formulas (Notepad mein kholein)
   - `theme\retail_theme.json` → colours
   - `design` → 3 photos: dashboard kaisa dikhna chahiye
   - `expected_values.md` → sahi numbers (check karne ke liye)

4. Power BI kholein → **File → Options and settings → Options → Current File → Data Load** → **Auto date/time** ka tick **hata dein** → OK.

---

## Step 1: 5 CSV files load karein

1. **Home → Get data → Text/CSV** → `data\fact_sales.csv` chunein → **Transform Data** dabayein (Load nahi).
2. Power Query khulega. Wahan **Home → New Source → Text/CSV** se baaki 4 files bhi jodein:
   `fact_inventory.csv`, `dim_product.csv`, `dim_store.csv`, `dim_date.csv`

## Step 2: Data types check karein (Power Query mein)

Har table pe click karke column ke upar wala icon dekhein. Ye types hone chahiye:

| Table | Column | Type |
|---|---|---|
| fact_sales | sale_date | **Date** |
| fact_sales | sale_id, quantity | Whole Number |
| fact_sales | unit_price, discount_pct, unit_cost | **Decimal Number** |
| fact_sales | store_id, product_id | Text |
| fact_inventory | inv_date | **Date** |
| fact_inventory | opening_stock, received_qty, sold_qty, closing_stock | Whole Number |
| dim_product | unit_price, unit_cost | Decimal Number |
| dim_date | Date, WeekStart | **Date** |
| dim_date | Year, MonthNum, WeekdayNum | Whole Number |

Galat ho to column ke icon pe click karke sahi type chunein. Phir **Home → Close & Apply**.

---

## Step 3: Relationships banayein (Model view)

Left side mein **Model view** icon (teen box wala) pe click karein. Sirf ye **6 relationships** honi chahiye:

| Se (many) | Tak (one) |
|---|---|
| fact_sales[sale_date] | dim_date[Date] |
| fact_sales[store_id] | dim_store[store_id] |
| fact_sales[product_id] | dim_product[product_id] |
| fact_inventory[inv_date] | dim_date[Date] |
| fact_inventory[store_id] | dim_store[store_id] |
| fact_inventory[product_id] | dim_product[product_id] |

- Banane ke liye: fact table ka column **drag karke** dim table ke column pe chhod dein.
- Cardinality **Many to one (\*:1)**, Cross filter **Single** hona chahiye.
- Power BI ne khud koi aur relationship banayi ho (jaise `unit_price` se `unit_price`), to use **Delete** karein.

## Step 4: Date table aur sorting

1. **Table view** mein `dim_date` chunein → **Table tools → Mark as date table** → column **Date** chunein → OK.
2. `dim_date` mein **Month** column chunein → **Column tools → Sort by column → MonthNum**.
3. **MonthYear** column → Sort by column → **MonthNum**.
4. **Weekday** column → Sort by column → **WeekdayNum**.

---

## Step 5: DAX measures banayein

1. **Home → Enter data** → table ka naam `_Measures` likhein → **Load**.
2. `dax\measures.dax` ko Notepad mein kholein.
3. **Pehle calculated column:** Table view → `fact_sales` chunein → **Table tools → New column** → `Discount Band = ...` wala poora formula paste karein → Enter.
4. **Ab measures:** Data pane mein `_Measures` chunein → **Home → New measure** → ek measure ka formula paste karein → Enter.
   - **File mein jis order mein hain, usi order mein banayein**, kyunki baad wale measures pehle wale measures ko use karte hain.
   - Har measure ke neeche `// Format:` likha hai. **Measure tools → Format** mein wahi set karein (Currency, Percentage, Decimal, Whole number).
5. Saare measures ban jaayen to `_Measures` table mein **Column1** pe right-click karke **Delete** karein.

**Kul:** 1 calculated column + 27 measures.

## Step 6: Theme lagayein

**View → Themes → Browse for themes** → `theme\retail_theme.json` chunein.

---

## Step 7: Page 1 — "Sales Overview"

Photo dekhein: `design\page1_sales_profit_overview.png`

Neeche wala page tab pe double-click karke naam rakhein: **Sales Overview**.

| Visual | Kahan se banayein | Fields |
|---|---|---|
| Title | Insert → Text box | "Retail Sales & Profit Overview" |
| 3 Slicers (Dropdown style) | Slicer | 1) dim_store[store_name] 2) dim_product[category] 3) dim_date[MonthYear] |
| 5 Cards | Card | Net Revenue, Gross Profit, Profit Margin %, Units Sold, Discount Amount (har card mein ek) |
| Combo chart | Line and clustered column chart | X-axis: dim_date[Month] · Column y-axis: Net Revenue · Line y-axis: Profit Margin % |
| Bar chart | Clustered bar chart | Y-axis: dim_product[category] · X-axis: Net Revenue · Tooltips: Profit Margin % |
| Column chart | Clustered column chart | X-axis: dim_store[store_name] · Y-axis: Net Revenue |
| Matrix | Matrix | Rows: dim_product[category] · Columns: dim_store[store_name] · Values: Profit Margin % |

**Matrix mein colour:** Values mein Profit Margin % ke arrow pe click karein → **Conditional formatting → Background color** → Gradient (lowest = red, highest = green).

## Step 8: Page 2 — "Inventory & Stockouts"

Photo dekhein: `design\page2_inventory_stockouts.png`

1. Naya page banayein (+), naam: **Inventory & Stockouts**.
2. Page 1 ke 3 slicers copy (Ctrl+C) karke yahan paste (Ctrl+V) karein. Power BI pooche to **Sync** chunein.

| Visual | Fields |
|---|---|
| 5 Cards | Avg Inventory Value, Inventory Turnover, Days of Inventory, Stockout Rate %, Excess Stock Value |
| Clustered bar chart | Y-axis: dim_store[store_name] · X-axis: Stockout Rate % |
| Scatter chart | Values: dim_product[product_name] · X-axis: Days of Inventory · Y-axis: Stockout Rate % · Legend: dim_product[category] |
| Table 1 (slow moving) | dim_product[product_name], Inventory Turnover, Days of Inventory, Movement Flag |
| Table 2 (stockouts) | dim_product[product_name], dim_product[category], Stockout Rate % |

**Table 1 mein sirf 7 slow products:** Filters pane → product_name → Filter type **Top N** → **Bottom 7** → By value: **Inventory Turnover** → Apply filter.
**Table 2 mein top 7:** product_name → **Top N** → **Top 7** → By value: **Stockout Rate %**.

## Step 9: Page 3 — "Discounts & Leakage"

Photo dekhein: `design\page3_discounts_leakage.png`

| Visual | Fields |
|---|---|
| 3 Slicers | Page 1 se copy, Sync |
| 4 Cards | Discount Amount, Discount % of Sales, Leakage Products, Discount Lost on Leakage Products |
| Clustered column chart | X-axis: fact_sales[Discount Band] · Y-axis: Profit Margin % · **Data labels: On** |
| Line chart | X-axis: dim_date[Month] · Y-axis: Discount % of Sales |
| Table | dim_product[product_name], Profit Margin %, Net Revenue, Discount Amount |

**Table mein sirf leakage products:** Filters pane → Profit Margin % → "Show items when the value" **is less than** `0.05` → Apply filter.

---

## Step 10: Numbers check karein ✅

Saare slicers khaali (koi selection nahi) rakhein, aur `expected_values.md` se milayein:

| Card | Sahi value |
|---|---|
| Net Revenue | ₹62,636,869 (card pe "62.64M" dikhega) |
| Profit Margin % | 23.58% |
| Units Sold | 329,731 |
| Inventory Turnover | 15.39 |
| Stockout Rate % | 7.57% |
| Excess Stock Value | ₹2,125,315 |
| Leakage Products | 5 |

**Number galat aaye to ye check karein:**
- Relationships theek hain? Sirf 6, aur sab Many-to-one.
- `discount_pct` ka type Decimal hai? Text hoga to galat aayega.
- Auto date/time band kiya? (Step 0)
- Measure ka formula poora copy hua? Kahin bracket chhoot to nahi gaya?

Phir bhi galat aaye to screenshot mujhe bhejiye.

## Step 11: Save aur screenshots

1. **File → Save as** → `retail_dashboard.pbix` (isi folder mein).
2. Har page ka screenshot lein: **Windows + Shift + S** → poora dashboard select karein → Paint mein paste karke save karein:
   `page1.png`, `page2.png`, `page3.png`
3. Teeno screenshots aur `.pbix` file mujhe bhejiye. Main inhe **GitHub pe upload** karke **LinkedIn project** mein link jod dunga.

---

## Interview ke liye: ye 5 baatein samajh lein

1. **SUMX** har row pe quantity × price × (1 − discount) nikaalta hai, phir sabko jodta hai. Isliye Net Revenue sahi aata hai.
2. **DIVIDE** divide-by-zero pe error nahi deta, blank deta hai.
3. **CALCULATE + DATEADD** pichle mahine ka revenue nikaalta hai. Isse month-on-month growth milta hai.
4. **AVERAGEX** har din ka stock value nikaal ke uska average leta hai. Isse Average Inventory Value milti hai.
5. **Star schema:** 2 fact tables (sales, inventory) aur 3 dimension tables (date, product, store). Ek hi slicer dono fact tables ko filter karta hai.

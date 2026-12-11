# Build the .pbix — step by step (Power BI Desktop, ~15 minutes)

## 1. Import the star schema

1. **Get Data → Text/CSV** and import all five files from `data/model/`:
   `fact_sales`, `dim_date`, `dim_customer`, `dim_product`, `dim_geography`.
2. In Power Query, confirm types: `date_key` whole number, `date` date,
   `sales`/`profit` decimal, `discount` decimal, `quantity` whole number.
3. **Close & Apply.**

## 2. Relationships (Model view)

Create these one-to-many relationships, single cross-filter direction
(dimension → fact):

| From | To |
|---|---|
| `dim_date[date_key]` | `fact_sales[date_key]` |
| `dim_customer[customer_id]` | `fact_sales[customer_id]` |
| `dim_product[product_id]` | `fact_sales[product_id]` |
| `dim_geography[geography_key]` | `fact_sales[geography_key]` |

Then select `dim_date` → **Mark as date table** → `date` column.
This is what makes YoY/YTD measures work.

## 3. Measures

Modeling → **New measure**, paste each measure from `dax/measures.dax`.
After adding the first four, check them against the expected values in
the comments (Total Sales $2,297,200.86, Total Profit $286,397.02,
margin 12.47%, orders 5,009). If a number differs, a relationship is
missing — fix that before building visuals.

## 4. Page 1 — Executive overview

- **4 KPI cards** across the top: Total Sales, Total Profit,
  Profit Margin %, Avg Order Value.
- **Line chart**: `dim_date[year_month]` × Total Sales (monthly trend).
- **Bar chart**: `dim_geography[region]` × Total Sales.
- **Donut chart**: `dim_customer[segment]` × Total Sales.
- **Clustered column**: `dim_product[category]` × Total Sales + Total
  Profit — this is the chart that exposes Furniture.
- **Slicers**: `dim_date[year]`, `dim_geography[region]`,
  `dim_customer[segment]`.

## 5. Page 2 — Profitability deep-dive

- **Bar chart**: `dim_product[sub_category]` × Total Profit, sorted
  ascending — Tables, Bookcases, Supplies below zero.
- **Cards**: Heavy Discount Lines, Heavy Discount Profit, Loss Lines %.
- **Scatter**: Avg Discount (x) × Profit Margin % (y), one point per
  sub-category — the discount/profit relationship in one picture.
- **Matrix**: category → sub-category rows, Total Sales / Total Profit /
  Profit Margin % columns, conditional formatting on margin.

## 6. Verify before you present

- Clear all slicers: KPI cards must read $2,297,200.86 / $286,397.02 /
  12.47% / $458.61.
- Slicer Year = 2018: Total Sales must read $733,215.26.
- Slicer Region = West: Total Sales must read $725,457.82.

If all three checks pass, the model, relationships, and measures are
correct — save as `sales-dashboard.pbix`.

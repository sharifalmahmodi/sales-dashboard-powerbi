# Sales Dashboard — Power BI

An interactive sales dashboard built on a star-schema data model with
DAX measures, analyzing 9,994 retail order lines (2015–2018): sales and
profit performance by time, region, category, and customer segment —
including where the business quietly loses money.

![Dashboard preview](images/dashboard-preview.png)

*The image above is a Python-generated preview of the dashboard's layout
and values, not a Power BI screenshot. Build the real `.pbix` in minutes
by following [BUILD_GUIDE.md](BUILD_GUIDE.md) — every number must match
the verified KPI table below.*

## Headline KPIs (verified by independent Python calculation)

| KPI | Value |
|---|---|
| Total sales | **$2,297,200.86** |
| Total profit | **$286,397.02** |
| Profit margin | **12.47%** |
| Orders | 5,009 |
| Avg order value | $458.61 |
| Units sold | 37,873 |

## Insights the dashboard surfaces

- **Furniture sells but barely profits**: $741,999.80 in sales produced
  only $18,451.27 profit (2.5% margin), versus Technology's $145,454.95
  profit on $836,154.03 sales (17.4%).
- **Tables lose money outright**: −$17,725.48 total profit, the worst
  sub-category; Bookcases (−$3,472.56) and Supplies (−$1,189.10) also
  lose. Copiers are the profit engine (+$55,617.82).
- **Heavy discounting destroys profit**: the 1,393 lines (13.9%)
  discounted 30% or more lost **$135,376.06** combined — nearly half of
  all profit earned elsewhere.
- **West leads regions** ($725,457.82), South trails ($391,721.90).
- **Consumer segment** is 51% of sales ($1,161,401.34); Corporate 31%,
  Home Office 19%.
- Growth is real but uneven: $484,247.50 (2015) → $470,532.51 (2016) →
  $609,205.60 (2017) → $733,215.26 (2018).

## Data model — star schema

The raw file (Sample Superstore, 10,800 rows in the public mirror)
contains 806 near-empty rows and 504 exact duplicates.
`python/prepare_star_schema.py` cleans it to **9,994 rows** and writes
the model Power BI imports:

```
                 dim_date (1,458)
                      |
dim_customer (793) — fact_sales (9,994) — dim_product (1,862)
                      |
                 dim_geography (604)
```

- `fact_sales` — one row per order line: sales, quantity, discount,
  profit + foreign keys. No descriptive text in the fact table.
- Dimensions carry the labels slicers use: segment, category /
  sub-category, region / state / city, and a full calendar table for
  time intelligence (YoY, YTD).

## Repository contents

| Path | What it is |
|---|---|
| `data/superstore.csv` | Raw dataset as downloaded (immutable) |
| `data/model/*.csv` | Cleaned star-schema tables, ready to import |
| `python/prepare_star_schema.py` | Cleaning + star schema + KPI check values |
| `python/make_preview.py` | Regenerates the preview image above |
| `dax/measures.dax` | All DAX measures, each with its expected value |
| `BUILD_GUIDE.md` | Step-by-step: import → relationships → measures → visuals |

## Tools

Power BI Desktop, DAX, Power Query, Python (pandas) for data preparation
and verification.

---

*Rebuilt in December 2026 after the original repository and .pbix were
lost; the data model, measures, and every KPI above were re-derived and
re-measured from the dataset in this repo.*

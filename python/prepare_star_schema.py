"""Prepare the Sales Dashboard data model.

Reads the raw Sample Superstore CSV, cleans it (the public mirror
contains 806 near-empty rows and 504 exact duplicates), and writes a
star schema that Power BI imports directly:

    data/model/fact_sales.csv      one row per order line, measures + keys
    data/model/dim_date.csv        calendar dimension
    data/model/dim_customer.csv    customer + segment
    data/model/dim_product.csv     product + category / sub-category
    data/model/dim_geography.csv   city / state / region

Run from the repo root:  python python/prepare_star_schema.py
Prints the KPI values the dashboard must show, so the Power BI numbers
can be verified against an independent calculation.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "superstore.csv"
OUT = ROOT / "data" / "model"


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(RAW, encoding="latin-1")
    raw_rows = len(df)
    # Near-empty rows in the mirror: everything except IDs is missing.
    df = df.dropna(subset=["Order Date", "Sales", "Profit"])
    df = df.drop_duplicates()
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    df = df.sort_values("Order Date").reset_index(drop=True)
    print(f"raw rows {raw_rows:,} -> clean rows {len(df):,}")
    return df


def build_star_schema(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    dim_date = (
        pd.DataFrame({"date": pd.date_range(df["Order Date"].min(),
                                            df["Order Date"].max(), freq="D")})
        .assign(
            date_key=lambda d: d["date"].dt.strftime("%Y%m%d").astype(int),
            year=lambda d: d["date"].dt.year,
            quarter=lambda d: d["date"].dt.quarter,
            month=lambda d: d["date"].dt.month,
            month_name=lambda d: d["date"].dt.strftime("%b"),
            year_month=lambda d: d["date"].dt.strftime("%Y-%m"),
        )
    )

    dim_customer = (
        df[["Customer ID", "Customer Name", "Segment"]]
        .drop_duplicates()
        .rename(columns={"Customer ID": "customer_id",
                         "Customer Name": "customer_name",
                         "Segment": "segment"})
        .sort_values("customer_id")
    )

    dim_product = (
        df[["Product ID", "Product Name", "Category", "Sub-Category"]]
        .drop_duplicates(subset=["Product ID"])
        .rename(columns={"Product ID": "product_id",
                         "Product Name": "product_name",
                         "Category": "category",
                         "Sub-Category": "sub_category"})
        .sort_values("product_id")
    )

    dim_geography = (
        df[["City", "State", "Region", "Country"]]
        .drop_duplicates()
        .rename(columns={"City": "city", "State": "state",
                         "Region": "region", "Country": "country"})
        .sort_values(["region", "state", "city"])
        .reset_index(drop=True)
    )
    dim_geography.insert(0, "geography_key", range(1, len(dim_geography) + 1))

    fact = df.merge(
        dim_geography,
        left_on=["City", "State", "Region", "Country"],
        right_on=["city", "state", "region", "country"],
        how="left",
    )
    fact_sales = pd.DataFrame({
        "order_id": fact["Order ID"],
        "date_key": fact["Order Date"].dt.strftime("%Y%m%d").astype(int),
        "customer_id": fact["Customer ID"],
        "product_id": fact["Product ID"],
        "geography_key": fact["geography_key"],
        "ship_mode": fact["Ship Mode"],
        "sales": fact["Sales"].round(2),
        "quantity": fact["Quantity"],
        "discount": fact["Discount"],
        "profit": fact["Profit"].round(2),
    })

    return {
        "fact_sales": fact_sales,
        "dim_date": dim_date,
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_geography": dim_geography,
    }


def print_kpis(df: pd.DataFrame) -> None:
    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    orders = df["Order ID"].nunique()
    print("\n--- KPI check values (dashboard must match these) ---")
    print(f"Total sales      ${total_sales:,.2f}")
    print(f"Total profit     ${total_profit:,.2f}")
    print(f"Profit margin    {100 * total_profit / total_sales:.2f}%")
    print(f"Orders           {orders:,}")
    print(f"Avg order value  ${total_sales / orders:,.2f}")
    print(f"Units sold       {df['Quantity'].sum():,}")
    print("\nSales by region:")
    print(df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
          .round(2).to_string())
    print("\nSales / profit by category:")
    print(df.groupby("Category")[["Sales", "Profit"]].sum().round(2).to_string())
    print("\nSales by segment:")
    print(df.groupby("Segment")["Sales"].sum().sort_values(ascending=False)
          .round(2).to_string())
    print("\nSales by year:")
    print(df.groupby(df["Order Date"].dt.year)["Sales"].sum().round(2).to_string())
    print("\nTop 5 sub-categories by profit:")
    print(df.groupby("Sub-Category")["Profit"].sum()
          .sort_values(ascending=False).head(5).round(2).to_string())
    print("\nBottom 3 sub-categories by profit:")
    print(df.groupby("Sub-Category")["Profit"].sum()
          .sort_values().head(3).round(2).to_string())
    heavy = df[df["Discount"] >= 0.3]
    print(f"\nLines with discount >= 30%: {len(heavy):,} "
          f"({100 * len(heavy) / len(df):.1f}% of lines), "
          f"profit ${heavy['Profit'].sum():,.2f}")


def main() -> None:
    df = load_clean()
    tables = build_star_schema(df)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
        print(f"wrote data/model/{name}.csv  ({len(table):,} rows)")
    print_kpis(df)


if __name__ == "__main__":
    main()

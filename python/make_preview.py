"""Generate a dashboard preview image from the cleaned data.

IMPORTANT: this PNG is a Python/matplotlib preview of the numbers and
layout — it is NOT a screenshot of Power BI. It exists so reviewers can
see the dashboard's content without opening Power BI Desktop. Build the
real .pbix by following BUILD_GUIDE.md; every value must match the KPI
check values printed by prepare_star_schema.py.

Run from the repo root:  python python/make_preview.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "dashboard-preview.png"

NAVY = "#14264B"
BLUE = "#3568D4"
TEAL = "#1B9AAA"
ORANGE = "#EF476F"
GREY = "#6C757D"


def main() -> None:
    df = pd.read_csv(ROOT / "data" / "superstore.csv", encoding="latin-1")
    df = df.dropna(subset=["Order Date", "Sales", "Profit"]).drop_duplicates()
    df["Order Date"] = pd.to_datetime(df["Order Date"])

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    orders = df["Order ID"].nunique()

    fig = plt.figure(figsize=(16, 9), facecolor="white")
    grid = fig.add_gridspec(3, 4, hspace=0.55, wspace=0.35,
                            left=0.05, right=0.97, top=0.86, bottom=0.08)
    fig.suptitle("Sales Dashboard — Sample Superstore (2015–2018)",
                 fontsize=20, fontweight="bold", color=NAVY, x=0.05, ha="left")
    fig.text(0.05, 0.915,
             "Python preview of the Power BI dashboard layout and values — "
             "not a Power BI screenshot",
             fontsize=11, color=GREY)

    kpis = [
        ("Total Sales", f"${total_sales:,.0f}"),
        ("Total Profit", f"${total_profit:,.0f}"),
        ("Profit Margin", f"{100 * total_profit / total_sales:.1f}%"),
        ("Avg Order Value", f"${total_sales / orders:,.0f}"),
    ]
    for i, (label, value) in enumerate(kpis):
        ax = fig.add_subplot(grid[0, i])
        ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="#EEF3FC",
                                   edgecolor=BLUE, linewidth=1.5,
                                   transform=ax.transAxes))
        ax.text(0.5, 0.68, value, ha="center", va="center", fontsize=22,
                fontweight="bold", color=NAVY, transform=ax.transAxes)
        ax.text(0.5, 0.28, label, ha="center", va="center", fontsize=12,
                color=GREY, transform=ax.transAxes)

    monthly = (df.set_index("Order Date")["Sales"]
               .resample("M").sum())
    ax = fig.add_subplot(grid[1, :2])
    ax.plot(monthly.index, monthly.values / 1000, color=BLUE, linewidth=2)
    ax.fill_between(monthly.index, monthly.values / 1000, color=BLUE, alpha=0.15)
    ax.set_title("Monthly sales trend (USD K)", color=NAVY, fontweight="bold")
    ax.tick_params(labelsize=9)
    ax.spines[["top", "right"]].set_visible(False)

    region = df.groupby("Region")["Sales"].sum().sort_values()
    ax = fig.add_subplot(grid[1, 2])
    ax.barh(region.index, region.values / 1000, color=TEAL)
    ax.set_title("Sales by region (USD K)", color=NAVY, fontweight="bold")
    ax.tick_params(labelsize=9)
    ax.spines[["top", "right"]].set_visible(False)

    segment = df.groupby("Segment")["Sales"].sum()
    ax = fig.add_subplot(grid[1, 3])
    ax.pie(segment.values, labels=segment.index, autopct="%1.0f%%",
           colors=[BLUE, TEAL, ORANGE], textprops={"fontsize": 9})
    ax.set_title("Sales by segment", color=NAVY, fontweight="bold")

    cat = df.groupby("Category")[["Sales", "Profit"]].sum() / 1000
    ax = fig.add_subplot(grid[2, :2])
    x = range(len(cat))
    ax.bar([i - 0.2 for i in x], cat["Sales"], width=0.4,
           label="Sales", color=BLUE)
    ax.bar([i + 0.2 for i in x], cat["Profit"], width=0.4,
           label="Profit", color=TEAL)
    ax.set_xticks(list(x), cat.index, fontsize=9)
    ax.set_title("Sales vs profit by category (USD K) — Furniture barely profits",
                 color=NAVY, fontweight="bold")
    ax.legend(fontsize=9, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)

    sub = (df.groupby("Sub-Category")["Profit"].sum()
           .sort_values().head(5) / 1000)
    ax = fig.add_subplot(grid[2, 2:])
    colors = [ORANGE if v < 0 else TEAL for v in sub.values]
    ax.barh(sub.index, sub.values, color=colors)
    ax.axvline(0, color=GREY, linewidth=1)
    ax.set_title("Least profitable sub-categories (USD K) — Tables lose 17.7K USD",
                 color=NAVY, fontweight="bold")
    ax.tick_params(labelsize=9)
    ax.spines[["top", "right"]].set_visible(False)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=130)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

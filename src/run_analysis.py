"""Run the analytical SQL against the DuckDB warehouse, write result tables to
outputs/tables/, and render figures to outputs/figures/.

Usage:
    python src/run_analysis.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "sql"
DB_PATH = ROOT / "data" / "retailrocket.duckdb"
TABLES = ROOT / "outputs" / "tables"
FIGS = ROOT / "outputs" / "figures"

plt.rcParams.update({"figure.dpi": 120, "font.size": 11, "axes.grid": True,
                     "grid.alpha": 0.25, "axes.spines.top": False,
                     "axes.spines.right": False})
BLUE, GREEN, RED, GREY = "#2563eb", "#16a34a", "#dc2626", "#94a3b8"


def run_sql(con: duckdb.DuckDBPyConnection, name: str) -> pd.DataFrame:
    query = (SQL / name).read_text()
    df = con.sql(query).df()
    df.to_csv(TABLES / name.replace(".sql", ".csv"), index=False)
    return df


def fig_funnel(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(df["stage"][::-1], df["visitors"][::-1],
                   color=[RED, GREEN, BLUE])
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
    for bar, (_, row) in zip(bars, df[::-1].iterrows()):
        label = f"{row['visitors']:,.0f}  ({row['pct_of_visitors']:.2f}% of visitors)"
        ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2,
                "  " + label, va="center", ha="left", fontsize=10)
    ax.set_xlim(0, df["visitors"].max() * 1.25)
    ax.set_title("Conversion funnel (distinct visitors)", fontweight="bold")
    ax.set_xlabel("Visitors")
    fig.tight_layout()
    fig.savefig(FIGS / "funnel.png")
    plt.close(fig)


def fig_retention(df: pd.DataFrame) -> None:
    pivot = df.pivot(index="cohort_week", columns="week_offset",
                     values="active_visitors")
    base = pivot[0]
    ret = pivot.div(base, axis=0) * 100.0
    # keep cohorts with a meaningful size and trim long tail of offsets
    ret = ret[ret.columns[ret.columns <= 12]]
    fig, ax = plt.subplots(figsize=(11, 6))
    data = ret.to_numpy(dtype=float)
    im = ax.imshow(np.ma.masked_invalid(data), aspect="auto", cmap="Blues",
                   vmin=0, vmax=max(8, np.nanpercentile(data[:, 1:], 95)))
    ax.set_xticks(range(ret.shape[1]))
    ax.set_xticklabels(ret.columns)
    ax.set_yticks(range(ret.shape[0]))
    ax.set_yticklabels([d.strftime("%Y-%m-%d") for d in ret.index], fontsize=8)
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            v = data[i, j]
            if not np.isnan(v) and v >= 0.05:
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7,
                        color="white" if v > 30 else "#1e293b")
    ax.set_xlabel("Weeks since first visit")
    ax.set_ylabel("Acquisition cohort (week)")
    ax.set_title("Weekly visitor retention (% of cohort active)", fontweight="bold")
    fig.colorbar(im, ax=ax, label="% active", fraction=0.025)
    fig.tight_layout()
    fig.savefig(FIGS / "retention_heatmap.png")
    plt.close(fig)


def fig_segment(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.bar(df["segment"], df["conversion_pct"], color=[GREEN, GREY],
                  width=0.55)
    for bar, v in zip(bars, df["conversion_pct"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f"{v:.2f}%", ha="center", va="bottom", fontweight="bold")
    ax.set_ylabel("Purchase conversion (%)")
    ax.set_ylim(0, df["conversion_pct"].max() * 1.25)
    ax.set_title("Conversion: returning vs single-day visitors", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGS / "segment_conversion.png")
    plt.close(fig)


def fig_latency(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    labels = [b.split(": ")[1] for b in df["latency_bucket"]]
    bars = ax.bar(labels, df["purchasers"], color=BLUE, width=0.6)
    total = df["purchasers"].sum()
    for bar, v in zip(bars, df["purchasers"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f"{100*v/total:.0f}%", ha="center", va="bottom", fontsize=10)
    ax.set_ylabel("Buyers")
    ax.set_title("Time from first view to first purchase", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGS / "purchase_latency.png")
    plt.close(fig)


def fig_weekly_trend(df: pd.DataFrame) -> None:
    d = df.copy()
    d["week"] = pd.to_datetime(d["week"])
    fig, ax1 = plt.subplots(figsize=(10, 4.6))
    ax1.plot(d["week"], d["views"], color=BLUE, label="Views")
    ax1.set_ylabel("Views", color=BLUE)
    ax1.tick_params(axis="y", labelcolor=BLUE)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e3:.0f}k"))
    ax2 = ax1.twinx()
    ax2.plot(d["week"], d["purchases"], color=GREEN, label="Purchases")
    ax2.set_ylabel("Purchases", color=GREEN)
    ax2.tick_params(axis="y", labelcolor=GREEN)
    ax2.grid(False)
    ax1.set_title("Weekly engagement trend", fontweight="bold")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(FIGS / "weekly_trend.png")
    plt.close(fig)


def fig_category(df: pd.DataFrame) -> None:
    if df.empty:
        return
    d = df.sort_values("view_to_purchase_pct", ascending=True).tail(15)
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(d["categoryid"].astype(str), d["view_to_purchase_pct"], color=BLUE)
    ax.set_xlabel("View -> purchase conversion (%)")
    ax.set_ylabel("Category id")
    ax.set_title("Best-converting categories (>=5k views)", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGS / "category_conversion.png")
    plt.close(fig)


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH), read_only=True)

    funnel = run_sql(con, "01_funnel.sql")
    cohort = run_sql(con, "02_cohort_retention.sql")
    abandon = run_sql(con, "03_cart_abandonment.sql")
    segment = run_sql(con, "04_segment_returning.sql")
    category = run_sql(con, "05_category_conversion.sql")
    latency = run_sql(con, "06_purchase_latency.sql")
    weekly = run_sql(con, "07_weekly_trend.sql")
    run_sql(con, "08_time_of_week.sql")

    fig_funnel(funnel)
    fig_retention(cohort)
    fig_segment(segment)
    fig_latency(latency)
    fig_weekly_trend(weekly)
    fig_category(category)

    print("Funnel:\n", funnel.to_string(index=False))
    print("\nCart abandonment:\n", abandon.to_string(index=False))
    print("\nSegment:\n", segment.to_string(index=False))
    print("\nTables -> outputs/tables/ ; Figures -> outputs/figures/")
    con.close()


if __name__ == "__main__":
    main()

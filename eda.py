#!/usr/bin/env python3
"""eda.py — exploratory data analysis with auto-generated charts.

Usage:
    python eda.py --input data/sales_clean.csv --outdir output/
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless chart rendering
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", palette="viridis")


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summary stats for numeric columns."""
    num = df.select_dtypes("number")
    if num.empty:
        return pd.DataFrame()
    return num.describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]


def categorical_summary(df: pd.DataFrame, max_unique: int = 20) -> dict[str, pd.Series]:
    """Value counts for low-cardinality text columns."""
    out = {}
    for col in df.select_dtypes(["object", "category"]).columns:
        if df[col].nunique() <= max_unique:
            out[col] = df[col].value_counts().head(10)
    return out


def chart_distributions(df: pd.DataFrame, outdir: Path) -> list[str]:
    """Histograms for numeric columns. Returns list of saved filenames."""
    saved = []
    for col in df.select_dtypes("number").columns[:8]:
        fig, ax = plt.subplots(figsize=(8, 4))
        df[col].dropna().hist(bins=30, ax=ax, color="#4c72b0", edgecolor="white")
        ax.set_title(f"Distribution: {col}")
        ax.set_xlabel(col)
        ax.set_ylabel("count")
        fname = f"dist_{col.replace(' ', '_').replace('/', '_')}.png"
        fig.savefig(outdir / fname, dpi=120, bbox_inches="tight")
        plt.close(fig)
        saved.append(fname)
    return saved


def chart_correlation(df: pd.DataFrame, outdir: Path) -> str | None:
    """Correlation heatmap when there are >=3 numeric columns."""
    num = df.select_dtypes("number")
    if num.shape[1] < 3:
        return None
    fig, ax = plt.subplots(figsize=(min(10, num.shape[1]), min(8, num.shape[1])))
    sns.heatmap(num.corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Correlation matrix")
    fname = "correlation.png"
    fig.savefig(outdir / fname, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return fname


def chart_top_categories(df: pd.DataFrame, outdir: Path) -> list[str]:
    """Bar charts for low-cardinality text columns."""
    saved = []
    for col, counts in categorical_summary(df).items():
        if counts.empty:
            continue
        fig, ax = plt.subplots(figsize=(8, 4))
        counts.plot.bar(ax=ax, color="#55a868", edgecolor="white")
        ax.set_title(f"Top values: {col}")
        ax.set_xlabel(col)
        ax.set_ylabel("count")
        ax.tick_params(axis="x", rotation=30)
        fname = f"cat_{col.replace(' ', '_').replace('/', '_')}.png"
        fig.savefig(outdir / fname, dpi=120, bbox_inches="tight")
        plt.close(fig)
        saved.append(fname)
    return saved


def run_eda(df: pd.DataFrame, outdir: Path) -> dict:
    """Full EDA pass. Returns a result dict for report.py to consume."""
    outdir.mkdir(parents=True, exist_ok=True)
    return {
        "shape": df.shape,
        "numeric_summary": numeric_summary(df),
        "categorical_summary": categorical_summary(df),
        "dist_charts": chart_distributions(df, outdir),
        "correlation_chart": chart_correlation(df, outdir),
        "category_charts": chart_top_categories(df, outdir),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="EDA + auto charts for a CSV.")
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--outdir", default=Path("output"), type=Path)
    args = ap.parse_args()

    if not args.input.exists():
        sys.exit(f"error: input file not found: {args.input}")

    df = pd.read_csv(args.input, parse_dates=True)
    result = run_eda(df, args.outdir)

    print(f"✓ EDA for {args.input.name} ({result['shape'][0]} rows × {result['shape'][1]} cols)")
    if not result["numeric_summary"].empty:
        print("\nNumeric summary:\n")
        print(result["numeric_summary"].round(2).to_string())
    charts = result["dist_charts"] + result["category_charts"]
    if result["correlation_chart"]:
        charts.append(result["correlation_chart"])
    print(f"\n✓ {len(charts)} charts saved to {args.outdir}/")


if __name__ == "__main__":
    main()

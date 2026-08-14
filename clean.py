#!/usr/bin/env python3
"""clean.py — data cleaning pipeline with a transparent cleaning report.

Usage:
    python clean.py --input data/sales_sample.csv --output data/sales_clean.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from utils import coerce_types, flag_outliers


def load(path: Path) -> pd.DataFrame:
    """Load CSV with forgiving defaults (handles mixed encodings)."""
    try:
        return pd.read_csv(path)
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="latin-1")


def clean(df: pd.DataFrame, drop_missing_threshold: float = 0.9) -> tuple[pd.DataFrame, list[str]]:
    """Run the cleaning pipeline. Returns (clean_df, log)."""
    log: list[str] = []
    n0 = len(df)

    # 1. Strip whitespace from column names
    renamed = {c: c.strip() for c in df.columns if c != c.strip()}
    if renamed:
        df = df.rename(columns=renamed)
        log.append(f"[names] stripped whitespace from {len(renamed)} column names")

    # 2. Drop fully-empty columns
    empty_cols = [c for c in df.columns if df[c].isna().all()]
    if empty_cols:
        df = df.drop(columns=empty_cols)
        log.append(f"[columns] dropped {len(empty_cols)} fully-empty columns: {empty_cols}")

    # 3. Drop duplicate rows
    dupes = int(df.duplicated().sum())
    if dupes:
        df = df.drop_duplicates()
        log.append(f"[rows] dropped {dupes} duplicate rows")

    # 4. Type coercion (logged in utils)
    df = coerce_types(df, log)

    # 5. Missing-value handling
    for col in df.columns:
        frac_missing = df[col].isna().mean()
        if frac_missing == 0:
            continue
        if frac_missing > drop_missing_threshold:
            df = df.drop(columns=[col])
            log.append(f"[missing] dropped column {col!r} ({frac_missing:.0%} missing)")
        elif df[col].dtype != object:
            median = df[col].median()
            df[col] = df[col].fillna(median)
            log.append(f"[missing] filled {col!r} with median {median}")
        else:
            mode = df[col].mode().iloc[0] if not df[col].mode().empty else "UNKNOWN"
            df[col] = df[col].fillna(mode)
            log.append(f"[missing] filled {col!r} with mode {mode!r}")

    # 6. Outlier flagging (report only — never silently dropped)
    outliers = flag_outliers(df)
    for col, mask in outliers.items():
        n_out = int(mask.sum())
        if n_out:
            log.append(f"[outliers] {col!r}: {n_out} IQR outliers flagged (kept, see report)")

    log.append(f"[summary] {n0} rows in -> {len(df)} rows out")
    return df, log


def main() -> None:
    ap = argparse.ArgumentParser(description="Clean a CSV with a transparent report.")
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()

    if not args.input.exists():
        sys.exit(f"error: input file not found: {args.input}")

    df = load(args.input)
    cleaned, log = clean(df)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False)

    print(f"✓ cleaned {args.input.name} -> {args.output}")
    print("Cleaning report:")
    for line in log:
        print("  " + line)


if __name__ == "__main__":
    main()

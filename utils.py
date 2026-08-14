"""Shared helpers for the data analyst toolkit."""
from __future__ import annotations

import re
from typing import Any

import pandas as pd

NUMERIC_COLS_THRESHOLD = 0.5  # fraction of numeric values needed to call a column numeric


def infer_type(series: pd.Series) -> str:
    """Infer a column's intended type: numeric, datetime, bool, or text."""
    s = series.dropna()
    if len(s) == 0:
        return "empty"
    if s.dtype == bool:
        return "bool"
    sample = s.head(200).astype(str).str.strip()
    numeric_hits = pd.to_numeric(sample, errors="coerce").notna().mean()
    if numeric_hits >= NUMERIC_COLS_THRESHOLD:
        return "numeric"
    date_hits = pd.to_datetime(sample, errors="coerce", format="mixed").notna().mean()
    if date_hits >= NUMERIC_COLS_THRESHOLD:
        return "datetime"
    bool_hits = sample.str.lower().isin({"true", "false", "yes", "no", "y", "n"}).mean()
    if bool_hits >= 0.9:
        return "bool"
    return "text"


def coerce_types(df: pd.DataFrame, log: list[str]) -> pd.DataFrame:
    """Coerce object columns to their inferred types. Mutations are logged."""
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == object:
            t = infer_type(df[col])
            if t == "numeric":
                df[col] = pd.to_numeric(df[col], errors="coerce")
                log.append(f"[type] {col!r} -> numeric")
            elif t == "datetime":
                df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
                log.append(f"[type] {col!r} -> datetime")
    return df


def iqr_outlier_bounds(values: pd.Series, k: float = 1.5) -> tuple[float, float]:
    """Return (low, high) bounds outside which values are IQR outliers."""
    q1, q3 = values.quantile(0.25), values.quantile(0.75)
    iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


def flag_outliers(df: pd.DataFrame, k: float = 1.5) -> dict[str, pd.Series]:
    """Return per-numeric-column boolean masks of IQR outliers."""
    flags: dict[str, pd.Series] = {}
    for col in df.select_dtypes("number").columns:
        low, high = iqr_outlier_bounds(df[col], k)
        flags[col] = (df[col] < low) | (df[col] > high)
    return flags


def format_number(x: Any, precision: int = 2) -> str:
    """Human-friendly number formatting for reports."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if abs(x) >= 1_000_000:
        return f"{x / 1_000_000:.{precision}f}M"
    if abs(x) >= 1_000:
        return f"{x / 1_000:.{precision}f}k"
    return f"{x:.{precision}f}"

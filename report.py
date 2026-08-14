#!/usr/bin/env python3
"""report.py — one-command client-ready Markdown/HTML report.

Usage:
    python report.py --input data/sales_clean.csv --outdir output/ --title "Q3 Sales Analysis"
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from eda import run_eda
from utils import format_number


def to_md_table(df: pd.DataFrame) -> str:
    """Markdown table renderer with no extra pandas dependencies."""
    if df.empty:
        return "_no data_\n"
    # Preserve meaningful row labels (e.g. metric names in describe() output)
    if not isinstance(df.index, pd.RangeIndex):
        df = df.reset_index().rename(columns={"index": ""})
    lines = ["| " + " | ".join(str(c) for c in df.columns) + " |",
             "|" + "|".join("---" for _ in df.columns) + "|"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines) + "\n"


def build_markdown(df: pd.DataFrame, result: dict, title: str) -> str:
    """Assemble the Markdown report from EDA results."""
    rows, cols = result["shape"]
    md = [
        f"# {title}",
        "",
        f"_Generated {datetime.now():%Y-%m-%d %H:%M} · {rows} rows × {cols} columns_",
        "",
        "## Column overview",
        "",
        to_md_table(pd.DataFrame({
            "column": df.columns,
            "dtype": [str(t) for t in df.dtypes],
            "missing": [f"{int(df[c].isna().sum())}" for c in df.columns],
            "unique": [str(df[c].nunique()) for c in df.columns],
        })),
        "",
    ]
    if not result["numeric_summary"].empty:
        md += ["## Numeric summary", "",
               to_md_table(result["numeric_summary"].round(2).map(format_number)), ""]
    if result["dist_charts"]:
        md += ["## Distributions", ""]
        md += [f"![{f}]({f})" for f in result["dist_charts"]]
        md.append("")
    if result["correlation_chart"]:
        md += ["## Correlations", "", f"![correlation]({result['correlation_chart']})", ""]
    if result["category_charts"]:
        md += ["## Category breakdowns", ""]
        md += [f"![{f}]({f})" for f in result["category_charts"]]
        md.append("")
    md += ["---", "_Built with data-analyst-toolkit._", ""]
    return "\n".join(md)


def md_to_html(md_text: str) -> str:
    """Tiny zero-dependency Markdown-ish converter: enough for this report."""
    import html as html_mod
    out = ["<!DOCTYPE html><html><head><meta charset='utf-8'>",
           "<style>body{font-family:system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#222}"
           "table{border-collapse:collapse;width:100%}td,th{border:1px solid #ddd;padding:6px 10px;text-align:left}"
           "th{background:#f5f5f5}img{max-width:100%}</style></head><body>"]
    in_table = False
    for line in md_text.split("\n"):
        s = line.strip()
        if s.startswith("|") and set(s.replace("|", "").replace("-", "").strip()) == set():
            continue  # separator row
        if s.startswith("|"):
            cells = [html_mod.escape(c.strip()) for c in s.strip("|").split("|")]
            if not in_table:
                out.append("<table>"); in_table = True
            tag = "th" if not any("<td" in o for o in out if "table" in o) and out[-1] == "<table>" else "td"
            out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + "</tr>")
            continue
        if in_table:
            out.append("</table>"); in_table = False
        if s.startswith("# "):
            out.append(f"<h1>{html_mod.escape(s[2:])}</h1>")
        elif s.startswith("## "):
            out.append(f"<h2>{html_mod.escape(s[3:])}</h2>")
        elif s == "---":
            out.append("<hr>")
        elif s.startswith("!["):
            alt, src = s[2:].split("](", 1)
            out.append(f"<img src='{html_mod.escape(src.rstrip(')'))}' alt='{html_mod.escape(alt)}'>")
        elif s.startswith("_") and s.endswith("_"):
            out.append(f"<p><em>{html_mod.escape(s[1:-1])}</em></p>")
        elif s:
            out.append(f"<p>{html_mod.escape(s)}</p>")
    if in_table:
        out.append("</table>")
    out.append("</body></html>")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a client-ready report.")
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--outdir", default=Path("output"), type=Path)
    ap.add_argument("--title", default="Data Analysis Report")
    args = ap.parse_args()

    if not args.input.exists():
        sys.exit(f"error: input file not found: {args.input}")

    df = pd.read_csv(args.input, parse_dates=True)
    result = run_eda(df, args.outdir)
    md = build_markdown(df, result, args.title)

    args.outdir.mkdir(parents=True, exist_ok=True)
    md_path = args.outdir / "report.md"
    html_path = args.outdir / "report.html"
    md_path.write_text(md, encoding="utf-8")
    html_path.write_text(md_to_html(md), encoding="utf-8")
    print(f"✓ report written: {md_path} and {html_path}")


if __name__ == "__main__":
    main()

# 📊 Data Analyst Toolkit

A lean, no-nonsense Python toolkit for everyday data analysis work — cleaning, EDA, and reporting — built for freelancers and analysts who want results fast without heavy frameworks.

## ✨ Features

- **`clean.py`** — Data cleaning pipeline: missing values, duplicates, type inference, outlier flagging (IQR), and a cleaning report.
- **`eda.py`** — Exploratory data analysis CLI: distributions, correlations, per-column stats, and auto-generated charts (matplotlib/seaborn).
- **`report.py`** — One-command Markdown/HTML report generator that bundles cleaning + EDA outputs into a deliverable you can hand to a client.
- **Sample dataset included** (`data/sales_sample.csv`) — synthetic e-commerce sales data so you can try everything immediately. Regenerate with `python make_sample.py`.

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) regenerate the messy sample dataset
python make_sample.py

# 3. Clean the sample data
python clean.py --input data/sales_sample.csv --output data/sales_clean.csv

# 4. Run EDA with charts
python eda.py --input data/sales_clean.csv --outdir output/

# 5. Generate a client-ready report
python report.py --input data/sales_clean.csv --outdir output/ --title "Q3 Sales Analysis"
```

## 📁 Structure

```
data-analyst-toolkit/
├── clean.py            # Cleaning pipeline + report
├── eda.py              # EDA + auto charts
├── report.py           # Markdown/HTML report generator
├── utils.py            # Shared helpers (type inference, IQR, formatting)
├── data/
│   └── sales_sample.csv
├── output/             # Generated charts & reports (gitignored)
├── requirements.txt
└── README.md
```

## 🧠 Design Principles

1. **CLI-first** — every script runs standalone with sensible defaults.
2. **Transparent** — every transformation is logged in the cleaning report (nothing silently mutated).
3. **Deliverable-oriented** — outputs are shaped for client handoff, not just notebooks.

## 📄 License

MIT — see [LICENSE](LICENSE).

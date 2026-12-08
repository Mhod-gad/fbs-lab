"""Plot the three fields with missing values in the Session 01 quality report."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "tmp" / "matplotlib"))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import pandas as pd


def main():
    customers = pd.read_csv(ROOT / "data" / "customers.csv", dtype="string", keep_default_na=False)
    accounts = pd.read_csv(
        ROOT / "data" / "savings_accounts.csv", dtype="string", keep_default_na=False
    )
    fields = {
        "Customer annual income": customers["annual_income_gbp"],
        "Customer age": customers["age"],
        "Savings account opening date": accounts["open_date"],
    }
    missing = {label: int(values.str.strip().eq("").sum()) for label, values in fields.items()}

    fig, ax = plt.subplots(figsize=(8.2, 3.7))
    fig.subplots_adjust(left=0.36, right=0.93, top=0.73, bottom=0.25)
    fig.text(0.06, 0.88, "Missing values in the lab data", fontsize=20, weight="bold")
    bars = ax.barh(list(missing), list(missing.values()), color="#12716C", height=0.58)
    ax.invert_yaxis()
    ax.bar_label(bars, padding=7, fontsize=12, weight="bold", color="#173438")
    ax.set_xlim(0, max(1, max(missing.values()) * 1.16))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.set_xlabel("Rows with a blank value")
    ax.tick_params(axis="both", length=0, pad=8)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DBE5E4")
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.text(
        0.06, 0.06,
        f"Sources: customers.csv ({len(customers):,} rows) and savings_accounts.csv ({len(accounts):,} rows)",
        fontsize=9, color="#415757",
    )
    target = ROOT / "outputs" / "session_01" / "missing_values.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=180)
    plt.close(fig)

    for label, count in missing.items():
        print(f"{label}: {count} of {len(fields[label]):,} rows missing")


if __name__ == "__main__":
    main()

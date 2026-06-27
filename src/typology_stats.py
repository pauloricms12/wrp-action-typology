"""
typology_stats.py
─────────────────────────────────────────────────────────────────────────────
Compute first-order typology frequencies for the Brazilian plans (20 states +
14 river basins) from the consolidated workbooks and save a horizontal bar
chart of the distribution.

Inputs:
    data/processed/brazilian_states.xlsx   (one sheet per state)
    data/processed/brazilian_basins.xlsx   (one sheet per basin)
Output:
    figures/typology_distribution_brazil.png

The 'Tipologia' column may carry the full hierarchy (e.g.
"Estudo - Diagnóstico - ..."); only the first-order label (before the first
'-' or '(') is kept for the count. "Não aplicável" rows are dropped.

Usage:
    python src/typology_stats.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)


def load_all_sheets(xlsx_path: Path) -> pd.DataFrame:
    """Read every sheet of a workbook and concatenate into one DataFrame."""
    sheets = pd.read_excel(xlsx_path, sheet_name=None)  # dict of {sheet: df}
    return pd.concat(sheets.values(), ignore_index=True)


def main() -> None:
    df_states = load_all_sheets(PROCESSED / "brazilian_states.xlsx")
    df_basins = load_all_sheets(PROCESSED / "brazilian_basins.xlsx")
    df = pd.concat([df_states, df_basins], ignore_index=True)

    # Keep only the first-order typology label, normalised to upper case so that
    # casing variants emitted by the model (e.g. "Ação de Gestão" vs
    # "Ação de gestão") collapse into the same first-order category.
    df["Tipologia"] = (
        df["Tipologia"].astype(str).str.split(r"[-(\(]").str[0].str.strip().str.upper()
    )

    counts = df["Tipologia"].value_counts().reset_index()
    counts.columns = ["Tipologia", "Total"]
    counts = counts[counts["Tipologia"].str.upper() != "NÃO APLICÁVEL"]
    counts = counts.sort_values("Total", ascending=False)

    print("First-order typology distribution (Brazil — states + basins):")
    print(counts.to_string(index=False))

    plt.figure(figsize=(10, max(len(counts) * 0.5, 3)))
    ax = sns.barplot(data=counts, y="Tipologia", x="Total", color="#2C6E91")
    if ax.containers:
        ax.bar_label(ax.containers[0], fmt="%.0f", label_type="center", color="white")
    plt.xlabel("Total")
    plt.ylabel("Tipologia")
    plt.grid(axis="x", alpha=0.3)
    sns.despine()
    plt.tight_layout()

    out_path = FIGURES / "typology_distribution_brazil.png"
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    print(f"\nSaved -> {out_path}")


if __name__ == "__main__":
    main()

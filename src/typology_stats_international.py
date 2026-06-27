#!/usr/bin/env python3
"""
tipologia_stats_international.py
──────────────────────────────────────────────────────────────────────────────
For every .md plan file inside  water/international_plans_actions/<country>/
parse the embedded actions table, compute typology statistics and save:

    <plan_name>_tipologia_stats.xlsx   ← in the same folder as the .md
    <plan_name>_tipologia_stats.png    ← in the same folder as the .md

Run from any directory:
    python water/tipologia_stats_international.py
"""

from __future__ import annotations

import io
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")          # headless – no display required
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

# ── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR    = Path(__file__).parent
ROOT          = SCRIPT_DIR.parent
BASE_DIR      = ROOT / "data" / "actions_raw" / "international"      # input .md tables
PROCESSED_DIR = ROOT / "data" / "processed" / "international"        # output .xlsx
FIGURES_DIR   = ROOT / "figures" / "international"                   # output .png

# ── Visual theme ─────────────────────────────────────────────────────────────
# Water-inspired palette: deep navy → sky blue (darkest = most frequent)
WATER_CMAP  = "Blues"
BG_COLOR    = "#F5F9FF"        # very light blue-white background
TITLE_COLOR = "#1B3A5C"        # deep navy
TEXT_DARK   = "#2C3E50"
TEXT_MID    = "#5D6D7E"
TEXT_LIGHT  = "#FFFFFF"
GRID_COLOR  = "#D5E8F5"
SPINE_COLOR = "#B0C4D8"

plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "axes.edgecolor":   SPINE_COLOR,
    "axes.linewidth":   0.8,
    "xtick.color":      TEXT_MID,
    "ytick.color":      TEXT_DARK,
})


# ── Markdown table parser ────────────────────────────────────────────────────
def _is_separator(line: str) -> bool:
    """True for lines like |---|---|..."""
    stripped = line.strip()
    return bool(re.fullmatch(r"\|[\s\-:|]+\|?", stripped))


def parse_md_table(md_path: Path) -> pd.DataFrame:
    """
    Extract the first pipe-separated table from *md_path*.
    Returns a DataFrame, or an empty DataFrame if no table is found.
    """
    lines = md_path.read_text(encoding="utf-8").splitlines()
    table_lines = [
        l.strip()
        for l in lines
        if l.strip().startswith("|") and not _is_separator(l)
    ]
    if not table_lines:
        return pd.DataFrame()

    def split_row(line: str) -> list[str]:
        return [cell.strip() for cell in line.strip("|").split("|")]

    rows = [split_row(l) for l in table_lines]
    header, data = rows[0], rows[1:]

    # Align column count (safety net for malformed rows)
    n_cols = len(header)
    aligned = [r[:n_cols] + [""] * max(0, n_cols - len(r)) for r in data]

    return pd.DataFrame(aligned, columns=header)


# ── Statistics ───────────────────────────────────────────────────────────────
NOT_APPLICABLE_PATTERN = re.compile(r"n[oã]o?\s+aplic", re.IGNORECASE)

def compute_stats(df: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    """
    Returns (stats_df, total_actions, not_applicable_count).
    stats_df has columns: Typology | Count | Percentage
    """
    typology_col = next(
        (c for c in df.columns if "typolog" in c.lower() or "tipolog" in c.lower()),
        None,
    )
    if typology_col is None:
        raise ValueError(f"No typology column found. Columns: {list(df.columns)}")

    # 1. Identifica a coluna de "Nº Medidas" (busca por termos comuns)
    medidas_col = next(
        (c for c in df.columns if "nº medidas" in c.lower() or "medidas" in c.lower()), 
        None
    )

    # 2. Cria um DataFrame temporário para facilitar a manipulação
    temp_df = pd.DataFrame()
    temp_df['Typology'] = df[typology_col].astype(str).str.strip()

    # 3. Define os valores de contagem (usa a coluna se existir, senão assume 1)
    if medidas_col:
        # pd.to_numeric com 'coerce' transforma textos em NaN. fillna(1) garante que linhas sem número contem como 1.
        temp_df['Count'] = pd.to_numeric(df[medidas_col], errors='coerce').fillna(1)
    else:
        temp_df['Count'] = 1

    total = int(temp_df['Count'].sum())

    # 4. Filtra e conta os "não aplicáveis" usando a nova coluna 'Count'
    nao_mask = temp_df['Typology'].str.match(NOT_APPLICABLE_PATTERN)
    nao_count = int(temp_df.loc[nao_mask, 'Count'].sum())

    # 5. Agrupa as tipologias válidas e soma os valores
    classified = temp_df[~nao_mask]
    vc = classified.groupby('Typology', as_index=False)['Count'].sum()
    
    # 6. Calcula a porcentagem e ordena
    vc["Percentage"] = (vc["Count"] / total * 100).round(2)
    vc = vc.sort_values("Count", ascending=False).reset_index(drop=True)

    return vc, total, nao_count


# ── Beautiful chart ──────────────────────────────────────────────────────────
def build_chart(
    stats: pd.DataFrame,
    plan_name: str,
    country: str,
    region: str,
    total: int,
    nao_count: int,
    out_path: Path,
) -> None:
    n = len(stats)
    if n == 0:
        print(f"    ⚠  No data to chart for {plan_name}")
        return

    fig_h = max(4.5, n * 0.68 + 2.8)
    fig, ax = plt.subplots(figsize=(13, fig_h))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # ── Color gradient (darkest bar = highest count) ──────────────────────
    cmap   = plt.get_cmap(WATER_CMAP)
    # map ranks to [0.35, 0.85] so bars stay in the readable middle
    ratios = np.linspace(0.82, 0.35, n)
    colors = [cmap(r) for r in ratios]

    bars = ax.barh(
        range(n),
        stats["Count"],
        color=colors,
        edgecolor="white",
        linewidth=0.9,
        height=0.68,
    )

    # ── Labels ─────────────────────────────────────────────────────────────
    max_val = stats["Count"].max()
    x_end   = max_val * 1.28          # axis limit with breathing room

    for i, (bar, row) in enumerate(zip(bars, stats.itertuples())):
        w   = bar.get_width()
        pct = row.Percentage

        if w / max_val >= 0.30:       # count label inside bar (white)
            ax.text(
                w * 0.97, i,
                f"{int(w):,}",
                va="center", ha="right",
                fontsize=9.5, fontweight="bold",
                color=TEXT_LIGHT,
            )
        else:                          # count label outside (dark)
            ax.text(
                w + max_val * 0.015, i,
                f"{int(w):,}",
                va="center", ha="left",
                fontsize=9.5, fontweight="bold",
                color=TEXT_DARK,
            )

        # Percentage always outside, after a small gap
        ax.text(
            w + max_val * 0.075, i,
            f"({pct:.1f}%)",
            va="center", ha="left",
            fontsize=8.5, color=TEXT_MID,
        )

    # ── Y-axis (typology labels) ────────────────────────────────────────
    ax.set_yticks(range(n))
    ax.set_yticklabels(stats["Typology"], fontsize=10)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0, pad=6)

    # ── X-axis ─────────────────────────────────────────────────────────
    ax.set_xlim(0, x_end)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True, nbins=6))
    ax.set_xlabel("Number of Actions", fontsize=10.5, labelpad=8, color=TEXT_MID)

    # ── Grid & spines ──────────────────────────────────────────────────
    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.9)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(SPINE_COLOR)

    # ── Titles ─────────────────────────────────────────────────────────
    clean_name = plan_name.replace("_", " ")
    classified = total - nao_count

    fig.text(
        0.06, 0.985,
        "Action Typology Distribution",
        ha="left", va="top",
        fontsize=14, fontweight="bold", color=TITLE_COLOR,
    )
    fig.text(
        0.06, 0.950,
        f"{country}  ·  {clean_name}  ·  {region}",
        ha="left", va="top",
        fontsize=10, color=TEXT_MID,
    )

    # ── Stats banner (bottom) ──────────────────────────────────────────
    nao_pct = nao_count / total * 100 if total else 0
    banner  = (
        f"Total actions: {total:,}     "
        f"Classified: {classified:,}     "
        f"Not applicable: {nao_count} ({nao_pct:.1f}%)     "
        f"Typologies found: {n}"
    )
    fig.text(
        0.5, 0.012,
        banner,
        ha="center", va="bottom",
        fontsize=8.5, color=TEXT_MID,
        style="italic",
    )

    plt.tight_layout(rect=[0, 0.03, 1, 0.93])
    fig.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"    ✓  Chart  → {out_path.name}")


# ── Excel export ─────────────────────────────────────────────────────────────
def save_excel(
    stats: pd.DataFrame,
    raw_df: pd.DataFrame,
    plan_name: str,
    country: str,
    region: str,
    total: int,
    nao_count: int,
    out_path: Path,
) -> None:
    """Write a nicely formatted Excel workbook with two sheets."""
    from openpyxl.styles import (
        Alignment, Border, Font, GradientFill, PatternFill, Side
    )
    from openpyxl.utils import get_column_letter

    classified = total - nao_count
    nao_pct    = nao_count / total * 100 if total else 0

    # ── Enrich stats with rank ──────────────────────────────────────────────
    export_df = stats.copy()
    export_df.insert(0, "Rank", range(1, len(export_df) + 1))
    export_df.rename(columns={"Percentage": "% of Total"}, inplace=True)

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        # Sheet 1: summary stats
        export_df.to_excel(writer, sheet_name="Typology Stats", index=False, startrow=4)

        ws = writer.sheets["Typology Stats"]

        # ── Header cells ────────────────────────────────────────────────
        navy_fill = PatternFill("solid", fgColor="1B3A5C")
        white_bold = Font(bold=True, color="FFFFFF", size=11)
        light_fill = PatternFill("solid", fgColor="EAF3FB")
        header_row_fill = PatternFill("solid", fgColor="2E6DA4")
        header_font = Font(bold=True, color="FFFFFF", size=10)
        thin = Side(style="thin", color="B0C4D8")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)

        ws["A1"] = "Action Typology Distribution"
        ws["A1"].font = Font(bold=True, size=14, color="1B3A5C")
        ws.merge_cells("A1:E1")
        ws["A1"].alignment = Alignment(horizontal="center")

        ws["A2"] = f"{country}  ·  {plan_name.replace('_', ' ')}  ·  {region}"
        ws["A2"].font = Font(size=10, color="5D6D7E", italic=True)
        ws.merge_cells("A2:E2")
        ws["A2"].alignment = Alignment(horizontal="center")

        ws["A3"] = (
            f"Total: {total:,}   |   Classified: {classified:,}   |   "
            f"Not applicable: {nao_count} ({nao_pct:.1f}%)"
        )
        ws["A3"].font = Font(size=9, color="5D6D7E")
        ws.merge_cells("A3:E3")
        ws["A3"].alignment = Alignment(horizontal="center")

        # Style the data table header (row 5 = startrow+1)
        for col_idx, col_name in enumerate(export_df.columns, start=1):
            cell = ws.cell(row=5, column=col_idx)
            cell.fill   = header_row_fill
            cell.font   = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center")

        # Style data rows
        for row_idx in range(6, 6 + len(export_df)):
            fill = light_fill if (row_idx % 2 == 0) else PatternFill("solid", fgColor="FFFFFF")
            for col_idx in range(1, len(export_df.columns) + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.fill   = fill
                cell.border = border
                cell.alignment = Alignment(horizontal="center")
                # Right-align text column
                if col_idx == 2:
                    cell.alignment = Alignment(horizontal="left")

        # Column widths
        col_widths = {"A": 8, "B": 38, "C": 12, "D": 14}
        for col, width in col_widths.items():
            ws.column_dimensions[col].width = width

        # Sheet 2: raw actions
        raw_df.to_excel(writer, sheet_name="Raw Actions", index=False)
        ws2 = writer.sheets["Raw Actions"]
        for col_cells in ws2.columns:
            max_len = max(len(str(c.value or "")) for c in col_cells)
            ws2.column_dimensions[get_column_letter(col_cells[0].column)].width = min(max_len + 3, 50)
        # Freeze header
        ws2.freeze_panes = "A2"

    print(f"    ✓  Excel → {out_path.name}")


# ── Process one plan file ────────────────────────────────────────────────────
def process_plan(md_path: Path) -> bool:
    plan_name = md_path.stem
    country   = md_path.parent.name

    print(f"\n  [{country}] {plan_name}")

    df = parse_md_table(md_path)
    if df.empty:
        print("    ⚠  No table found — skipping.")
        return False

    try:
        stats, total, nao_count = compute_stats(df)
    except ValueError as exc:
        print(f"    ✗  Error: {exc}")
        return False

    if total == 0:
        print("    ⚠  Table is empty — skipping.")
        return False

    # Infer region from the data
    region_col = next((c for c in df.columns if "region" in c.lower()), None)
    if region_col and not df[region_col].dropna().empty:
        unique_regions = df[region_col].dropna().unique()
        region = unique_regions[0] if len(unique_regions) == 1 else "; ".join(unique_regions[:3])
    else:
        region = plan_name.replace("_", " ")

    # Mirror the <Country>/ sub-folder structure into processed/ and figures/,
    # keeping the raw-data folder (data/actions_raw/) clean of generated files.
    rel_dir   = md_path.relative_to(BASE_DIR).parent      # e.g. "Spain"
    xlsx_dir  = PROCESSED_DIR / rel_dir
    png_dir   = FIGURES_DIR / rel_dir
    xlsx_dir.mkdir(parents=True, exist_ok=True)
    png_dir.mkdir(parents=True, exist_ok=True)
    png_path  = png_dir / f"{plan_name}_tipologia_stats.png"
    xlsx_path = xlsx_dir / f"{plan_name}_tipologia_stats.xlsx"

    save_excel(stats, df, plan_name, country, region, total, nao_count, xlsx_path)
    build_chart(stats, plan_name, country, region, total, nao_count, png_path)

    return True


# ── Main ─────────────────────────────────────────────────────────────────────
def main() -> None:
    if not BASE_DIR.exists():
        sys.exit(f"ERROR: directory not found → {BASE_DIR}")

    md_files = sorted(BASE_DIR.rglob("*.md"))
    if not md_files:
        sys.exit(f"ERROR: no .md files found under {BASE_DIR}")

    print(f"Found {len(md_files)} plan file(s) under {BASE_DIR.relative_to(ROOT)}\n")

    ok_count = 0
    for md_path in md_files:
        if md_path.name == "PROGRESS.md":   # skip meta-files
            continue
        if process_plan(md_path):
            ok_count += 1

    print(f"\n{'─'*60}")
    print(f"Done — processed {ok_count} plan(s) successfully.")


if __name__ == "__main__":
    main()

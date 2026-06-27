"""
consolidate_basins.py
─────────────────────────────────────────────────────────────────────────────
Consolidate the 14 per-basin Markdown action tables into a single multi-sheet
Excel workbook (one sheet per river basin).

    data/actions_raw/brazilian_basins/*.md  ->  data/processed/brazilian_basins.xlsx

Conversion follows the paper's Methods (Markdown -> HTML via Pandoc ->
pandas.read_html) with a pandas.read_csv fallback when Pandoc is absent.

Usage:
    python src/consolidate_basins.py
"""

from __future__ import annotations

import pipeline_utils as pu

INPUT_DIR = pu.DATA_DIR / "actions_raw" / "brazilian_basins"
OUTPUT_XLSX = pu.DATA_DIR / "processed" / "brazilian_basins.xlsx"


def main() -> None:
    pu.consolidate_to_excel(INPUT_DIR, OUTPUT_XLSX)


if __name__ == "__main__":
    main()

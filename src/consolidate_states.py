"""
consolidate_states.py
─────────────────────────────────────────────────────────────────────────────
Consolidate the 20 per-state Markdown action tables into a single multi-sheet
Excel workbook (one sheet per state).

    data/actions_raw/brazilian_states/*.md  ->  data/processed/brazilian_states.xlsx

Conversion follows the paper's Methods (Markdown -> HTML via Pandoc ->
pandas.read_html) with a pandas.read_csv fallback when Pandoc is absent.

Usage:
    python src/consolidate_states.py
"""

from __future__ import annotations

import pipeline_utils as pu

INPUT_DIR = pu.DATA_DIR / "actions_raw" / "brazilian_states"
OUTPUT_XLSX = pu.DATA_DIR / "processed" / "brazilian_states.xlsx"


def main() -> None:
    pu.consolidate_to_excel(INPUT_DIR, OUTPUT_XLSX)


if __name__ == "__main__":
    main()

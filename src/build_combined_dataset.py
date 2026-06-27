"""
build_combined_dataset.py
─────────────────────────────────────────────────────────────────────────────
Merge all 53 plans (20 Brazilian states + 14 Brazilian basins + 19 international)
into ONE tidy table — one row per classified action — so the whole dataset can be
opened or analysed from a single file.

Outputs:
    data/processed/all_actions.csv
    data/processed/all_actions.xlsx   (single sheet "all_actions")

Unified columns:
    plan_code              stable code (e.g. BR-ST-SP, BR-BA-Doce, ES-EBR)
    scope                  brazilian_state | brazilian_basin | international
    country                Brazil, Spain, France, …
    unit                   state (UF) / basin name / international region
    action_original        action text, verbatim, in the source language
    action_english         English translation (international only; '' for Brazil)
    typology_first_order   canonical English first-order category (13 categories)
    typology_original      first-order label exactly as produced (PT or EN)
    subtypes               subtype hierarchy string
    n_measures             number of underlying measures/actions the row represents:
                           1 for an individual action; the source "Nº Medidas" value
                           for AGGREGATED rows (e.g. Spanish IPH-type and Texas
                           strategy-type rows). Dataset action count = sum(n_measures).
    is_aggregated          True when the row stands for several measures (n_measures>1)
    source_file            relative path of the source table

Sources:
    data/processed/brazilian_states.xlsx   (one sheet per state)
    data/processed/brazilian_basins.xlsx   (one sheet per basin)
    data/actions_raw/international/<Country>/<Region>.md   (19 tables)
    config/plans_international.json         (international plan codes)

Usage:
    python src/build_combined_dataset.py
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

import pipeline_utils as pu

ROOT = pu.ROOT
PROCESSED = ROOT / "data" / "processed"
INTL_RAW = ROOT / "data" / "actions_raw" / "international"

# ── Canonical 13 first-order categories (+ "Not applicable") ──────────────────
# Map every first-order label (Portuguese OR English, upper-cased) to one
# canonical English category, so Brazilian and international rows are comparable.
CANONICAL = {
    # Portuguese (Brazilian plans)            # English (international plans)
    "OBRA": "Infrastructure Work",            "INFRASTRUCTURE WORK": "Infrastructure Work",
    "SERVIÇO": "Service",                     "SERVICE": "Service",
    "ESTUDO": "Study",                        "STUDY": "Study",
    "PROJETO": "Project",                     "PROJECT": "Project",
    "PROGRAMA": "Program",                    "PROGRAM": "Program",
    "AÇÃO DE FISCALIZAÇÃO": "Inspection Action", "INSPECTION ACTION": "Inspection Action",
    "CADASTRO": "Registry",                   "REGISTRY": "Registry",
    "AÇÃO DE MONITORAMENTO": "Monitoring Action", "MONITORING ACTION": "Monitoring Action",
    "FORMAÇÃO DE RECURSOS HUMANOS": "Human Resources Development",
    "HUMAN RESOURCES DEVELOPMENT": "Human Resources Development",
    "AÇÃO DE EDUCAÇÃO E SENSIBILIZAÇÃO": "Education and Awareness Action",
    "EDUCATION AND AWARENESS ACTION": "Education and Awareness Action",
    "NORMA": "Norm",                          "NORM": "Norm",
    "DESENVOLVIMENTO INSTITUCIONAL": "Institutional Development",
    "INSTITUTIONAL DEVELOPMENT": "Institutional Development",
    "AÇÃO DE GESTÃO": "Management Action",     "MANAGEMENT ACTION": "Management Action",
    "NÃO APLICÁVEL": "Not applicable",        "NOT APPLICABLE": "Not applicable",
    "NAO APLICAVEL": "Not applicable",
}


def first_order(label) -> tuple[str, str]:
    """Return (canonical_english_category, original_first_order_label)."""
    original = re.split(r"[-(\(]", str(label))[0].strip()
    if original.lower() in ("", "nan", "none"):
        return "Unclassified", ""
    canonical = CANONICAL.get(original.upper(), original)  # keep original if unmapped
    return canonical, original


def measure_count(value) -> tuple[int, bool]:
    """Parse a 'Nº Medidas' cell. Return (count, is_aggregated).

    Individual action rows (no measure count) -> (1, False).
    Aggregated rows carrying a number n        -> (n, True).
    """
    m = re.search(r"\d[\d.,]*", str(value))
    if not m:
        return 1, False
    n = int(re.sub(r"[.,]", "", m.group()))
    return (n, True) if n > 0 else (1, False)


def _find(cols, *needles):
    """Find the first column whose name contains any needle (case-insensitive)."""
    for c in cols:
        for n in needles:
            if n.lower() in str(c).lower():
                return c
    return None


def slugify(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", str(name)).strip("_")
    return s


def rows_from_brazil(xlsx_path: Path, scope: str, unit_col: str, code_prefix: str):
    sheets = pd.read_excel(xlsx_path, sheet_name=None)
    out = []
    for sheet, df in sheets.items():
        if df.empty:
            continue
        c_act = _find(df.columns, "Ação", "Acao", "Action")
        c_typ = _find(df.columns, "Tipologia", "Typology")
        c_sub = _find(df.columns, "Subtipos", "Subtypes")
        for _, r in df.iterrows():
            canon, orig = first_order(r.get(c_typ, ""))
            action_pt = str(r.get(c_act, "")).strip()
            out.append({
                "plan_code": f"{code_prefix}-{slugify(sheet)}",
                "scope": scope,
                "country": "Brazil",
                "unit": sheet,
                "action_original": action_pt,
                "action_english": "",  # Brazilian text kept verbatim in Portuguese
                "typology_first_order": canon,
                "typology_original": orig,
                "subtypes": str(r.get(c_sub, "")).strip(),
                "n_measures": 1,
                "is_aggregated": False,
                "source_file": f"data/processed/{xlsx_path.name} [sheet: {sheet}]",
            })
    return out


def rows_from_international(code_by_key: dict):
    out = []
    for md_path in sorted(INTL_RAW.rglob("*.md")):
        key = md_path.relative_to(INTL_RAW).with_suffix("").as_posix()  # e.g. Spain/Ebro
        df = pu.md_table_to_df(md_path)
        if df.empty:
            continue
        c_orig = _find(df.columns, "Action (Original)", "Original", "Ação")
        c_en = _find(df.columns, "Action (English)", "English")
        c_typ = _find(df.columns, "Typology", "Tipologia")
        c_sub = _find(df.columns, "Subtypes", "Subtipos")
        c_ctry = _find(df.columns, "Country")
        c_reg = _find(df.columns, "Region")
        c_nm = _find(df.columns, "Medidas", "Measures")
        code = code_by_key.get(key, key)
        for _, r in df.iterrows():
            canon, orig = first_order(r.get(c_typ, ""))
            n_meas, aggregated = measure_count(r.get(c_nm, "")) if c_nm else (1, False)
            out.append({
                "plan_code": code,
                "scope": "international",
                "country": str(r.get(c_ctry, "")).strip() if c_ctry else "",
                "unit": str(r.get(c_reg, "")).strip() if c_reg else key.split("/")[-1],
                "action_original": str(r.get(c_orig, "")).strip(),
                "action_english": str(r.get(c_en, "")).strip() if c_en else "",
                "typology_first_order": canon,
                "typology_original": orig,
                "subtypes": str(r.get(c_sub, "")).strip(),
                "n_measures": n_meas,
                "is_aggregated": aggregated,
                "source_file": f"data/actions_raw/international/{md_path.relative_to(INTL_RAW).as_posix()}",
            })
    return out


def main() -> None:
    code_by_key = {k: v["code"] for k, v in pu.load_config("plans_international.json").items()}

    rows = []
    rows += rows_from_brazil(PROCESSED / "brazilian_states.xlsx", "brazilian_state", "Estado", "BR-ST")
    rows += rows_from_brazil(PROCESSED / "brazilian_basins.xlsx", "brazilian_basin", "Bacia", "BR-BA")
    rows += rows_from_international(code_by_key)

    cols = ["plan_code", "scope", "country", "unit", "action_original", "action_english",
            "typology_first_order", "typology_original", "subtypes",
            "n_measures", "is_aggregated", "source_file"]
    df = pd.DataFrame(rows, columns=cols)
    # Drop rows with no action text (empty separator artefacts, if any)
    df = df[df["action_original"].str.strip().astype(bool)].reset_index(drop=True)

    csv_path = PROCESSED / "all_actions.csv"
    xlsx_path = PROCESSED / "all_actions.xlsx"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")  # BOM → opens cleanly in Excel
    df.to_excel(xlsx_path, index=False, sheet_name="all_actions")

    total_rows = len(df)
    total_measures = int(df["n_measures"].sum())
    print(f"Combined dataset across {df['plan_code'].nunique()} plans")
    print(f"  classified table rows : {total_rows}")
    print(f"  total actions/measures: {total_measures}  (= sum of n_measures; aggregated rows counted by Nº Medidas)")
    print(f"  aggregated rows       : {int(df['is_aggregated'].sum())}")
    print(f"\n  table rows by scope:\n{df['scope'].value_counts().to_string()}")
    print(f"\n  actions/measures by scope:\n{df.groupby('scope')['n_measures'].sum().to_string()}")
    print(f"\n  first-order typology (by table rows):\n{df['typology_first_order'].value_counts().to_string()}")
    print(f"\nSaved -> {csv_path}")
    print(f"Saved -> {xlsx_path}")


if __name__ == "__main__":
    main()

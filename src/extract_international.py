"""
extract_international.py
─────────────────────────────────────────────────────────────────────────────
Extract and classify actions from the 19 INTERNATIONAL water resources plans
using Gemini, in ENGLISH.

This script codifies the previously-manual international extraction workflow
documented in docs/international_extraction_notes.md. It mirrors the Gemini
upload/generate logic of the Brazilian scripts, but:
  * uses the ENGLISH prompt (prompts/prompt_en.txt) + English typology
    (typology/typology_en_*.md), because the instructions sent to the model
    must be in English for the international plans;
  * source documents may be in Spanish / French / Chinese / Portuguese — the
    model translates each action into English while keeping the original text;
  * output schema has 6 columns:
        Action (Original) | Action (English) | Typology | Subtypes | Country | Region
  * each plan carries a 'grain' (extraction granularity) and 'pages' from
    config/plans_international.json; output paths preserve the
    <Country>/<Region>.md layout.

Language routing summary (the bilingual design):
    origin = brazilian     -> language = pt  -> extract_states.py / extract_basins.py
    origin = international  -> language = en  -> this script

Usage:
    export GEMINI_API_KEY='your-key'
    python src/extract_international.py
"""

from __future__ import annotations

import pipeline_utils as pu

LANGUAGE = "en"
CONFIG_FILE = "plans_international.json"
INPUT_DIR = pu.DATA_DIR / "raw_pdfs" / "international"
OUTPUT_DIR = pu.DATA_DIR / "actions_raw" / "international"


def main() -> None:
    pu.configure_api()
    model = pu.get_model()

    typology_text, typology_table = pu.load_typology(LANGUAGE)
    template = pu.load_prompt_template(LANGUAGE)
    config = pu.load_config(CONFIG_FILE)

    for i, (plan_key, plan_cfg) in enumerate(sorted(config.items())):
        country = plan_cfg["country"]
        region = plan_cfg["region"]
        grain = plan_cfg.get("grain", "Individual actions")
        pages = plan_cfg.get("pages", "whole document")
        pdf_rel = plan_cfg["pdf"]

        pdf_path = INPUT_DIR / pdf_rel
        output_path = OUTPUT_DIR / f"{plan_key}.md"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"\n{'='*50}\n[{i}] {plan_key} | {country} — {region}\n"
              f"     grain: {grain} | pages: {pages}")
        if output_path.exists():
            print(f"Output '{output_path.name}' already exists. Skipping.")
            continue
        if not pdf_path.exists():
            print(f"WARNING: PDF not found: {pdf_path}. Skipping.")
            continue

        prompt = pu.fill_prompt(
            template,
            COUNTRY=country,
            REGION=region,
            GRAIN=grain,
            PAGES=pages,
            TYPOLOGY_TEXT=typology_text,
            TYPOLOGY_TABLE=typology_table,
        )

        try:
            text = pu.extract_table(model, pdf_path, prompt,
                                    display_name=pdf_path.name)
            if text:
                table = pu.clean_markdown_table(
                    text, ["| Action (Original)", "| Action", "| Ação"])
                output_path.write_text(table, encoding="utf-8")
                print(f"Saved -> {output_path}")
        except Exception as e:
            print(f"Error processing {plan_key}: {e}")


if __name__ == "__main__":
    main()

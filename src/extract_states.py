"""
extract_states.py
─────────────────────────────────────────────────────────────────────────────
Extract and classify actions from the 20 Brazilian STATE water resources plans
(PERH) using Gemini, in PORTUGUESE.

Pipeline (per plan):
  1. Read per-state config from config/plans_states.json (keyword + language).
  2. Build the Portuguese prompt from prompts/prompt_pt.txt, injecting the
     bilingual typology schema (typology/typology_pt_*.md).
  3. Upload data/raw_pdfs/brazilian_states/<UF>.pdf and ask Gemini to return a
     Markdown table:  Ação | Tipologia | Subtipos | Estado.
  4. Save data/actions_raw/brazilian_states/<UF>.md.

Language routing: this script is for Brazilian plans, so it always uses the
Portuguese prompt + Portuguese typology (language = 'pt'). The international
counterpart (extract_international.py) uses the English prompt.

Usage:
    export GEMINI_API_KEY='your-key'
    python src/extract_states.py
"""

from __future__ import annotations

import os

import pipeline_utils as pu

LANGUAGE = "pt"
CONFIG_FILE = "plans_states.json"
INPUT_DIR = pu.DATA_DIR / "raw_pdfs" / "brazilian_states"
OUTPUT_DIR = pu.DATA_DIR / "actions_raw" / "brazilian_states"


def main() -> None:
    pu.configure_api()
    model = pu.get_model()

    typology_text, typology_table = pu.load_typology(LANGUAGE)
    template = pu.load_prompt_template(LANGUAGE)
    config = pu.load_config(CONFIG_FILE)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for i, filename in enumerate(sorted(os.listdir(INPUT_DIR))):
        if not filename.lower().endswith(".pdf"):
            continue

        sigla = os.path.splitext(filename)[0].upper()
        plan_cfg = config.get(sigla, {})
        keyword = plan_cfg.get("keyword", "ações")
        pages = plan_cfg.get("pages", "todo o documento")
        unit_label = plan_cfg.get("unit_label", "Estado")

        output_path = OUTPUT_DIR / f"{sigla}.md"
        print(f"\n{'='*50}\n[{i}] {filename} | Estado: {sigla} | keyword: {keyword}")
        if output_path.exists():
            print(f"Output '{output_path.name}' already exists. Skipping.")
            continue

        prompt = pu.fill_prompt(
            template,
            UNIT_LABEL=unit_label,
            PLAN_NAME=sigla,
            KEYWORD=keyword,
            PAGES=pages,
            TYPOLOGY_TEXT=typology_text,
            TYPOLOGY_TABLE=typology_table,
        )

        try:
            text = pu.extract_table(model, INPUT_DIR / filename, prompt,
                                    display_name=filename)
            if text:
                table = pu.clean_markdown_table(text, ["| Ação", "| Action"])
                output_path.write_text(table, encoding="utf-8")
                print(f"Saved -> {output_path}")
        except Exception as e:
            print(f"Error processing {filename}: {e}")


if __name__ == "__main__":
    main()

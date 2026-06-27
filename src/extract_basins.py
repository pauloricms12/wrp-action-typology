"""
extract_basins.py
─────────────────────────────────────────────────────────────────────────────
Extract and classify actions from the 14 Brazilian RIVER-BASIN water resources
plans using Gemini, in PORTUGUESE.

Identical design to extract_states.py, with two differences taken from the
original basin script:
  * each plan carries an explicit PAGE RANGE (config 'pages') used to scope the
    extraction to the document's action tables;
  * the geographic unit column is 'Bacia' instead of 'Estado'.

Pipeline (per plan):
  1. Read per-basin config from config/plans_basins.json (keyword + pages).
  2. Build the Portuguese prompt from prompts/prompt_pt.txt + typology_pt_*.md.
  3. Upload data/raw_pdfs/brazilian_basins/<Basin>.pdf and ask Gemini for a
     Markdown table:  Ação | Tipologia | Subtipos | Bacia.
  4. Save data/actions_raw/brazilian_basins/<Basin>.md.

Usage:
    export GEMINI_API_KEY='your-key'
    python src/extract_basins.py
"""

from __future__ import annotations

import os

import pipeline_utils as pu

LANGUAGE = "pt"
CONFIG_FILE = "plans_basins.json"
INPUT_DIR = pu.DATA_DIR / "raw_pdfs" / "brazilian_basins"
OUTPUT_DIR = pu.DATA_DIR / "actions_raw" / "brazilian_basins"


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

        basin = os.path.splitext(filename)[0]
        plan_cfg = config.get(basin)
        if not plan_cfg:
            print(f"WARNING: no config for basin '{basin}'. Using generic defaults.")
            plan_cfg = {"keyword": "Ações", "pages": "todo o documento"}

        keyword = plan_cfg["keyword"]
        pages = plan_cfg["pages"]
        unit_label = plan_cfg.get("unit_label", "Bacia")

        output_path = OUTPUT_DIR / f"{basin}.md"
        print(f"\n{'='*50}\n[{i}] {filename} | Bacia: {basin} | "
              f"keyword: {keyword} | pages: {pages}")
        if output_path.exists():
            print(f"Output '{output_path.name}' already exists. Skipping.")
            continue

        prompt = pu.fill_prompt(
            template,
            UNIT_LABEL=unit_label,
            PLAN_NAME=basin,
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

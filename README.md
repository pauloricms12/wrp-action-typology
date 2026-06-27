# Water Action Typology — Data & Code

Reproducible dataset and pipeline for the article:

> **Foundations for Water Governance: Action Typology of Water Resources Plans
> Based on Deliverable-Oriented Classification**
> *Water* (MDPI), 2026 — DOI: `10.3390/PLACEHOLDER`
> Repository DOI (Zenodo, always resolves to the latest version): [`10.5281/zenodo.20967259`](https://doi.org/10.5281/zenodo.20967259)

**In plain terms:** water resources plans list thousands of *actions* (works,
studies, programmes, etc.). This project provides a consistent way to **label every
action by type**, and applies it to 53 real plans. You get (a) the labelling scheme,
(b) the spreadsheets with every action already labelled, and (c) the code that
produced them.

This repository contains a **deliverable-oriented action typology** for Water
Resources Plans (WRPs) — **13 first-order categories and 160 subtypes** — together
with the hybrid **human + LLM** (artificial-intelligence) pipeline used to extract and
classify actions, and the resulting validated dataset of **~11,270 classified actions**
across **53 plans**:

| Group | Plans | Language | Source |
|---|---:|---|---|
| Brazilian state plans (PERH) | 20 | Portuguese | `data/raw_pdfs/brazilian_states/` |
| Brazilian river-basin plans | 14 | Portuguese | `data/raw_pdfs/brazilian_basins/` |
| International plans | 19 | English (translated) | `data/raw_pdfs/international/` |

Applicability of the typology across the validation corpus: **99.6%**.

---

## Where do I find things? (no coding required)

Most people will only want to **look at the data and results** — you do **not** need
to run any code or install anything for that. Just open the files below.

| I want to… | Open this |
|---|---|
| **⭐ Get the WHOLE dataset in one file** (all 53 plans, one row per action) | [`data/processed/all_actions.csv`](data/processed/all_actions.csv) · [`data/processed/all_actions.xlsx`](data/processed/all_actions.xlsx) |
| **See the full classification scheme** (the 13 categories + 160 subtypes) | [`typology/typology_en_table.md`](typology/typology_en_table.md) (English) · [`typology/typology_pt_table.md`](typology/typology_pt_table.md) (Portuguese) |
| **See actions per plan** — Brazilian states | [`data/processed/brazilian_states.xlsx`](data/processed/brazilian_states.xlsx) (one tab per state) |
| **…Brazilian river basins** | [`data/processed/brazilian_basins.xlsx`](data/processed/brazilian_basins.xlsx) (one tab per basin) |
| **…international plans** | [`data/processed/international/`](data/processed/international/) (one Excel per plan) |
| **Read the original plan documents (PDFs)** | [`data/raw_pdfs/`](data/raw_pdfs/) |
| **See the figures from the paper** (maps, charts) | [`figures/`](figures/) |
| **Know exactly where each international action came from** (page/table in the PDF) | [`docs/international_provenance.md`](docs/international_provenance.md) |
| **Cite this work** | [`CITATION.cff`](CITATION.cff) |

> 💡 The Excel files in `data/processed/` are the **final dataset**. The Markdown
> files in `data/actions_raw/` hold the same tables in plain-text form (one file
> per plan), in case you prefer to read them in a text editor or on GitHub.

Only continue past this point if you want to **re-run** the extraction/analysis yourself.

---

## Repository structure

```
wrp-action-typology/
├── typology/        Bilingual classification schema (13 categories / 160 subtypes)
│   ├── typology_pt_table.md / typology_pt_text.md   (Portuguese)
│   └── typology_en_table.md / typology_en_text.md   (English)
├── prompts/         Externalized LLM prompt templates
│   ├── prompt_pt.txt   (Brazilian plans)
│   └── prompt_en.txt   (international plans)
├── config/          Per-plan configuration (keyword, pages, language, provenance)
│   ├── plans_states.json
│   ├── plans_basins.json
│   └── plans_international.json
├── src/             Pipeline code (extraction → consolidation → stats → maps)
├── data/
│   ├── raw_pdfs/        Source plan PDFs (brazilian_states / brazilian_basins / international)
│   ├── actions_raw/     One extracted+classified Markdown table per plan
│   ├── processed/       Consolidated, analysis-ready Excel workbooks
│   └── shapefiles/      Geodata used by the map figures (IBGE / ANA-SNIRH / Natural Earth)
├── figures/         Generated figures (typology distribution, choropleth maps, pipeline)
└── docs/            Methods notes + international action provenance
```

---

## The bilingual design (PT/EN prompt routing)

The classification **typology is the same** for every plan; only the **language of
the instructions sent to the model** changes with the plan's origin:

```
origin = "brazilian"     →  language = "pt"  →  prompt_pt.txt + typology_pt_*.md
origin = "international"  →  language = "en"  →  prompt_en.txt + typology_en_*.md
```

Each plan declares its `language`/`origin` in the `config/*.json` files, and the
matching extraction script loads the correct prompt template and typology pair at
runtime. The typology is maintained in **both languages** (`typology/`) so the
13 categories / 160 subtypes are applied consistently regardless of prompt
language. See [src/pipeline_utils.py](src/pipeline_utils.py) (`load_typology`,
`load_prompt_template`, `fill_prompt`).

---

## Requirements

- **Python ≥ 3.9** with the packages in [requirements.txt](requirements.txt):
  `pip install -r requirements.txt`
- **Pandoc** (system dependency, used by the consolidation step to convert
  Markdown → HTML): https://pandoc.org  (e.g. `sudo apt install pandoc`).
  A `pandas.read_csv` fallback runs automatically if Pandoc is absent.
- **A Google Gemini API key**, only needed to *re-run extraction* (not to use the
  already-extracted data):
  ```bash
  export GEMINI_API_KEY='your-key'
  ```
  The key is read from the environment and is **never** stored in the code.

---

## Reproducing the pipeline

The extracted data is already provided, so steps 2–4 reproduce the analysis
without any API calls. Step 1 re-runs the LLM extraction (requires `GEMINI_API_KEY`).

```bash
# 1) EXTRACT + CLASSIFY  (LLM; writes data/actions_raw/...)
python src/extract_states.py          # 20 Brazilian state plans   (Portuguese prompt)
python src/extract_basins.py          # 14 Brazilian basin plans   (Portuguese prompt)
python src/extract_international.py    # 19 international plans      (English prompt)

# 2) CONSOLIDATE  (Markdown tables → multi-sheet Excel; one sheet per plan)
python src/consolidate_states.py      # → data/processed/brazilian_states.xlsx
python src/consolidate_basins.py      # → data/processed/brazilian_basins.xlsx
python src/build_combined_dataset.py  # → data/processed/all_actions.csv + .xlsx (all 53 plans)

# 3) STATISTICS
python src/typology_stats.py                 # Brazil typology distribution → figures/
python src/typology_stats_international.py    # per-plan international stats (xlsx + png)

# 4) MAPS  (require data/shapefiles/)
python src/plot_map_states.py         # → figures/Figura_Estados_Analisados.png
python src/plot_map_basins.py         # → figures/Figura_3_Bacias_Brasil_Numerada.png
python src/plot_map_countries.py      # → figures/Mapa_Mundi_Paises_Analisados.png
```

---

## The dataset

The easiest entry point is the **combined table** with all 53 plans together,
`data/processed/all_actions.csv` (and `.xlsx`) — built by
[`src/build_combined_dataset.py`](src/build_combined_dataset.py). One row per
classified action, with a canonical English first-order category so Brazilian and
international rows are directly comparable:

| Column | Description |
|---|---|
| `plan_code` | Stable plan code (e.g. `BR-ST-SP`, `BR-BA-Doce`, `ES-EBR`). |
| `scope` | `brazilian_state` · `brazilian_basin` · `international`. |
| `country` / `unit` | Country and the state (UF) / basin / region. |
| `action_original` | Action text, verbatim, in the source language. |
| `action_english` | English translation (international rows only). |
| `typology_first_order` | Canonical English first-order category (one of the 13). |
| `typology_original` | First-order label exactly as produced (PT or EN). |
| `subtypes` | Subtype hierarchy. |
| `n_measures` | **How many underlying measures the row represents** — `1` for an individual action; the plan's `Nº Medidas` value for aggregated rows. |
| `is_aggregated` | `True` when the row stands for several measures. |
| `source_file` | Where the row came from. |

> **Counting note (important).** The table has **3,329 rows**, but some international
> rows are *aggregated* — a single row (e.g. a Spanish "IPH measure type" or a Texas
> "strategy type") stands for many measures, recorded in `n_measures`. The full
> action count reported in the article (**~11,270**) is therefore
> **`sum(n_measures)` ≈ 11,298**, not the number of rows. Use rows for category
> structure, and `sum(n_measures)` for totals.

### Source tables behind the combined file

**Per-plan tables** live in `data/actions_raw/` (Markdown). **Consolidated
workbooks** live in `data/processed/` (Excel, one sheet per plan).

**Brazilian plans** (`brazilian_states.xlsx`, `brazilian_basins.xlsx`):

| Column | Description |
|---|---|
| `Ação` | The action text, verbatim from the plan (named by the plan's keyword). |
| `Tipologia` | First-order typology (one of the 13 categories). |
| `Subtipos` | Subtype hierarchy (`2nd - 3rd - 4th order …`), hyphen-separated; `Não aplicável` when no clear fit. |
| `Estado` / `Bacia` | State abbreviation (UF) or river-basin name. |

**International plans** (`data/actions_raw/international/<Country>/<Region>.md`):

| Column | Description |
|---|---|
| `Action (Original)` | Action text verbatim, in the document's original language. |
| `Action (English)` | Concise English translation/summary. |
| `Typology` | First-order typology (one of the 13 categories). |
| `Subtypes` | Subtype hierarchy; `Not applicable` when no clear fit. |
| `Country` / `Region` | Plan location. |
| `Nº Medidas` | *(Spain & Texas only)* number of underlying measures/projects per row. |

**Action provenance.** For the international plans, `config/plans_international.json`
records, per plan, a stable **plan `code`** (e.g. `ES-EBR`, `FR-RM`, `IE-NAT`) and a
**`source`** block (the exact table/section the actions were taken from, the
document page numbers, any PDF-vs-printed page offset, and the row count). A
readable summary is in [docs/international_provenance.md](docs/international_provenance.md).

---

## How to cite

Please cite **both** the article and this repository (see [CITATION.cff](CITATION.cff)):

> *Foundations for Water Governance: Action Typology of Water Resources Plans
> Based on Deliverable-Oriented Classification.* Water (MDPI), 2026.
> doi:10.3390/PLACEHOLDER
>
> Dataset & code: doi:10.5281/zenodo.20967259

## License

[CC BY 4.0](LICENSE) for the original contributions (typology, datasets, code).
Source plan PDFs remain under the terms of their issuing agencies; shapefiles
under their original public-source terms (IBGE, ANA/SNIRH, Natural Earth).

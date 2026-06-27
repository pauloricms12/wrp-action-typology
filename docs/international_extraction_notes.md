# International Plans — Manual Extraction Notes

> These notes document the per-plan extraction conventions (grain, page ranges,
> source tables) used for the 19 international plans. The original extraction was
> performed interactively; `src/extract_international.py` codifies the same workflow.

---

# Session Context — International Plans Action Extraction

> **Purpose:** Quick-start briefing for a new session or after context compaction.
> Read this + [PROGRESS.md](PROGRESS.md) before doing anything else.

---

## 1. What this project is

Extract water management **actions / measures** from international river basin plans (PDFs) and classify them using a 13-category English typology. Output: one Markdown table per plan, one file per plan.

**Working directory:** `water/international_plans_actions/`  
**PDFs live in:** `water/international_plans/{Country}/`  
**Typology reference:** `water/typology.md` (English) · `water/tipologia.md` (Portuguese original)

---

## 2. Output schema (every file)

```markdown
| Action (Original) | Action (English) | Typology | Subtypes | Country | Region |
|---|---|---|---|---|---|
```

- **Action (Original):** verbatim text from the PDF (original language)
- **Action (English):** concise English translation
- **Typology:** exactly one of the 13 first-order categories (see §4)
- **Subtypes:** `2nd Order - 3rd Order - 4th Order` hierarchy; `Not applicable` when no clear match
- **Country / Region:** as in PROGRESS.md

Output path: `{Country}/{Region_slug}.md` — e.g. `Spain/Guadalquivir.md`

---

## 3. Extraction grain — established precedents

| Plan type | Grain used | Why |
|---|---|---|
| Mexico PHR | "Línea de acción" level (Tablas 10.x.x in Annex X.1) | Hundreds of individual projects below; líneas are meaningful units |
| Australia Victoria | Individual actions (all enumerated in implementation table) | Document is a flat action list |
| Portugal PGRH mainland (RH1–RH8) | PTE programme category (37 categories, WFD Art.11 framework) | Parte 1 only has programme-level data; individual measures in separate Parte 2 |
| Portugal Madeira | Individual measures from Quadro 1 (pp. S-7–S-11) | 61 measures explicitly listed |
| Spain Ebro | IPH Reporting Type row (Tabla 12.16) + 12 normative measures (Tabla 12.14) + 1 private initiative (§3.7) | 17 tipo rows (15 active + Types 8 and 10 with 0) + 12 normative + 1 private; Nº Medidas column added |
| Spain Tajo | IPH type row (Tabla 9, 19 rows incl. Types 10, 17, 18 with 0) | 648 active measures total; Nº Medidas column added |
| Spain Guadalquivir | IPH type row (Tabla 10, 17 rows incl. Types 8 and 10 with 0) | Condensed from previous 66 sub-type rows; 830 vivas; Nº Medidas column added |
| Spain Duero | IPH type row (Tabla 34, 17 rows) | Condensed from previous 37 sub-section rows; 1,354 total measures, 2,265 M€; Nº Medidas column added |
| Spain Segura | IPH group row (Tabla 22, 19 rows incl. Groups 08 and 18 with 0) | 737 individual measures in Annex I fiches not enumerated; Nº Medidas column added |
| USA Texas SWP ch.7 | SWP strategy type row (14 rows) | REVISED 2026-05-29: sourced from Excel, one row per strategy type; Nº Medidas = project count per type |
| France Corse | OSMOSE code (Chapter 2, 39 codes) + WFD Art.11-3 paragraph (Chapter 4, 23 entries) | Chapter 2 = Corse-specific complementary measures at OSMOSE code level; Chapter 4 = national regulatory baseline (A–L), analogous to Portugal PTE |
| France RM & Adour-Garonne | Same OSMOSE structure as Corse | RM has more OSMOSE codes (+11 vs Corse); same grain |
| South Africa NWRS3 | Strategic objective / programme level (like Mexico) | National strategy doc; individual projects not enumerated |
| Spain Júcar | IPH type row (Tabla 58, 19 rows) | Condensed to tipo grain; 492 measures, 2,185 M€; Nº Medidas column added |
| Ireland National RBMP | Individual action row (151 rows) | Chapter 9 is a flat numbered action list |
| Lake Chad Basin SAP | Action Area level (25 rows, AA x.x) | Intermediate level between EQO and individual numbered actions (x.x.x) |
| China 14th FYP | Sub-section level within action chapters III–XI (41 rows) | National strategy plan — same grain as Mexico PHR líneas de acción |
| India Maharashtra SWP | Section/sub-section level §8.1–§20 (32 rows) | State water policy — same grain as South Africa NWRS3 strategic objectives |

---

## 4. The 13 typology categories (first-order only)

1. Infrastructure Work
2. Service
3. Study
4. Project
5. Program
6. Inspection Action
7. Registry
8. Monitoring Action
9. Human Resources Development
10. Education and Awareness Action
11. Norm
12. Institutional Development
13. Management Action

Full hierarchy in `water/typology.md`. Use `Not applicable` for Subtypes when the 2nd-order detail doesn't fit.

---

## 5. Standard workflow for each plan

```
1. Mark row 🔄 in PROGRESS.md
2. Read PDF pages 1–10 (cover + TOC) → identify target sections and page ranges
3. Read target pages in ≤20-page blocks
4. Write {Country}/{Region}.md with the extraction table
5. Mark row ✅ in PROGRESS.md; fill Output link + Notes
```

**PROGRESS.md edit pattern** (the file uses Unicode emoji — always rewrite the full file with `Write` if `Edit` fails due to character matching issues).

---

## 6. Current status snapshot

**24 PLANS COMPLETE** as of 2026-05-29.

| # | Country | Region | Pages | Status |
|---|---|---:|---:|---|
| 1 | Mexico | RHA VII Cuencas Centrales | 126 | ✅ |
| 2 | Australia | Victoria — Central & Gippsland | 39 | ✅ |
| 3 | Portugal | RH1 Minho-Lima | 68 | ✅ |
| 4 | Portugal | RH2 Cávado-Ave-Leça | 63 | ✅ |
| 5 | Portugal | RH3 Douro | 69 | ✅ |
| 6 | Portugal | RH6 Sado-Mira | 64 | ✅ |
| 7 | Portugal | RH7 Guadiana | 70 | ✅ |
| 8 | Portugal | RH8 Algarve | 65 | ✅ |
| 9 | Portugal | Madeira | 50 | ✅ |
| 10 | Spain | Ebro | 54 | ✅ |
| 11 | Spain | Tajo | 22 | ✅ |
| 12 | Spain | Guadalquivir | 83 | ✅ |
| 13 | Spain | Duero | 166 | ✅ |
| 14 | USA-Texas | Texas ch.7 | 22 | ✅ |
| 15 | Spain | Segura | 183 | ✅ |
| 16 | France | Corse | 97 | ✅ |
| 17 | France | Rhône-Méditerranée & Corse | 286 | ✅ |
| 18 | France | Adour-Garonne | 435 | ✅ |
| 19 | South Africa | National NWRS3 | 148 | ✅ |
| 20 | Spain | Júcar | 1415 | ✅ |
| 21 | Ireland | National RBMP | ~126 | ✅ |
| 22 | Lake Chad Basin | Lake Chad Basin (multinational) | ~29 | ✅ |
| 23 | China | National (14th FYP) | 49 | ✅ |
| 24 | India | Maharashtra | 21 | ✅ |

**All plans complete.** To add new plans, see §"How to add a new plan" in PROGRESS.md.

---

## 7. Key decisions & conventions

- **Spain plans**: individual measures stored in PHWeb database, not enumerated in PDFs. Extract at IPH type level using each basin's summary table (Tabla 9/10/12.16/22/34/58); all plans include Nº Medidas column; Types/Groups with 0 measures included for completeness.
- **Portugal mainland plans**: Parte 1 PDFs only contain 2nd-cycle programme review with the 37-category PTE framework (WFD Art.11). The 3rd-cycle individual measures are in separate Parte 2/3 documents not available here.
- **France Corse PDM**: two-layer structure — OSMOSE codes (Ch.2 complementary measures, Corse-specific) + national regulatory baseline A–L (Ch.4, same across all French basins). Extracted both at code/paragraph level. Chapter 3 (territorial measures per water body) = too granular, not extracted.
- **France RM / Adour-Garonne**: same OSMOSE structure as Corse; RM has +11 OSMOSE codes; Adour-Garonne uses slightly different referential code names (GOU/ASS/IND/AGR/COL/RES/MIA) but same logic.
- **South Africa NWRS3**: national-level strategy → extract at strategic objective / programme level (same as Mexico líneas de acción).
- **USA-Texas SWP** (REVISED 2026-05-29): sourced from Excel (2022SWP_SWPAmd3_RecommendedProjects.xlsx), 14 rows at strategy type grain, Nº Medidas = project count per type; chapter07 PDF for context only.
- **Júcar** (1415 pp): condensed to 19 IPH-type rows at Tabla 58 grain. 492 total measures, 2,185.6 M€.
- **Ireland RBMP**: flat action list in Chapter 9 table (pp.110-126) → individual action grain (~151 rows).
- **Lake Chad SAP**: Action Area level (AA x.x) — intermediate between EQO and individual numbered actions x.x.x.
- **China 14th FYP** (十四五水安全保障规划): national strategy plan in Chinese; grain = sub-section (一)(二)... within action chapters III–XI; 41 rows total; analogous to Mexico PHR líneas de acción.
- **India Maharashtra SWP 2019**: state-level water policy in English; grain = section/sub-section §8.1–§20; 32 rows; analogous to South Africa NWRS3 strategic objectives.
- **PROGRESS.md**: always `Write` the full file when updating (emoji characters cause `Edit` matching failures).

---

## 8. File locations

```
water/
├── typology.md                          ← English typology (13 categories, full hierarchy)
├── typology_text.md                     ← English typology with textual definitions
├── tipologia.md                         ← Portuguese original
├── international_plans/
│   ├── {Country}/
│   │   └── *.pdf                        ← source PDFs
│   └── International_Plans.xlsx         ← original inventory spreadsheet
└── international_plans_actions/
    ├── PROGRESS.md                      ← tracking table (source of truth)
    ├── CONTEXT.md                       ← this file
    ├── Mexico/RHA_VII_Cuencas_Centrales.md
    ├── Australia/Central_Gippsland.md
    ├── Portugal/RH1_Minho_Lima.md … RH8_Algarve.md, Madeira.md
    ├── Spain/Ebro.md, Tajo.md, Guadalquivir.md, Duero.md, Segura.md, Jucar.md
    ├── France/Corse.md, Rhone_Mediterranee.md, Adour_Garonne.md
    ├── South_Africa/NWRS3.md
    ├── USA-Texas/Texas_chapter07.md
    ├── Ireland/Ireland_National.md
    ├── LakeChad/Lake_Chad_Basin.md
    ├── China/China_National_14FYP.md
    └── India/Maharashtra_State_Water_Policy.md
```

---

## 9. How to resume

```
"Process the next ⏳ plan in PROGRESS.md"
```

Or target a specific plan:

```
"Process France/Rhône-Méditerranée (AERMC_2022_PDM_RM_LEGER.pdf)"
```


---

# Progress / Plan Inventory (source of truth for the 19 plans)

# Progress — International Plans Action Extraction

This file tracks the extraction progress for each water resources plan in `water/international_plans/`.

**Status legend:**
- ⏳ pending
- 🔄 analyzing
- ✅ finished
- ⚠️ partial
- ❌ blocked

## Plans

| Country | Region | PDF | Pages | Status | Output | Notes |
|---|---|---|---:|---|---|---|
| Mexico | RHA VII — Cuencas Centrales | PHR_2021-2024_RHA_VII_CUENCAS_CENTRALES.pdf | 126 | ✅ | [Mexico/RHA_VII_Cuencas_Centrales.md](Mexico/RHA_VII_Cuencas_Centrales.md) | 97 líneas de acción across 6 objectives (Obj.1 water supply/sanitation, Obj.2 irrigation/agricultural water, Obj.3 flood/drought risk, Obj.4 water quality/ecosystems, Obj.5 governance, Obj.6 education/capacity); extracted at "línea de acción" level (not individual project level) |
| Australia | Victoria — Central & Gippsland | central-and-gippsland-region-sustainable-water-strategy-implementation-plan.pdf | 39 | ✅ | [Australia/Central_Gippsland.md](Australia/Central_Gippsland.md) | 96 actions across Ch2–10 (Ch5 has no implementation actions); all individually enumerated |
| Portugal | RH1 Minho-Lima | PGRH_3_RH1_Parte1.pdf | 68 | ✅ | [Portugal/RH1_Minho_Lima.md](Portugal/RH1_Minho_Lima.md) | Parte 1 only covers 2nd-cycle review; 37 PTE programme categories (standard national framework); 111 individual measures not enumerated |
| Portugal | RH2 Cávado-Ave-Leça | PGRH_3_RH2_Parte1.pdf | 63 | ✅ | [Portugal/RH2_Cavado_Ave_Leca.md](Portugal/RH2_Cavado_Ave_Leca.md) | Same PTE programme structure as RH1; individual measures not enumerated in Parte 1 |
| Portugal | RH3 Douro | PGRH_3_RH3_Parte1.pdf | 69 | ✅ | [Portugal/RH3_Douro.md](Portugal/RH3_Douro.md) | Same PTE programme structure as RH1; individual measures not enumerated in Parte 1 |
| Portugal | RH6 Sado-Mira | PGRH_3_RH6_Parte1.pdf | 64 | ✅ | [Portugal/RH6_Sado_Mira.md](Portugal/RH6_Sado_Mira.md) | Same PTE programme structure as RH1; individual measures not enumerated in Parte 1 |
| Portugal | RH7 Guadiana | PGRH_3_RH7_Parte1.pdf | 70 | ✅ | [Portugal/RH7_Guadiana.md](Portugal/RH7_Guadiana.md) | Same PTE programme structure as RH1; individual measures not enumerated in Parte 1 |
| Portugal | RH8 Algarve | PGRH_3_RH8_Parte1.pdf | 65 | ✅ | [Portugal/RH8_Algarve.md](Portugal/RH8_Algarve.md) | Same PTE programme structure as RH1; individual measures not enumerated in Parte 1 |
| Portugal | Madeira | ISerie-041-2024-03-13sup.pdf | 50 | ✅ | [Portugal/Madeira.md](Portugal/Madeira.md) | 61 measures across AT1–AT8; Quadro 1 (pp. S-7–S-11) is the master list; pp. S-13–S-22 give financial details; pp. S-23–S-50 are monitoring indicator panels only |
| France | Rhône-Méditerranée & Corse | AERMC_2022_PDM_RM_LEGER.pdf | 286 | ✅ | [France/Rhone_Mediterranee.md](France/Rhone_Mediterranee.md) | 73 rows: 50 OSMOSE codes (Ch.2 complementary measures — AGR×10, ASS×7, DEC×1, IND×7, MIA×19, RES×6) + 23 national regulatory baseline entries (Ch.4 §4.1 + §4.2 A-i through L); total PDM cost 3,207 M€ (~534 M€/yr); largest pressure: urban/industrial nutrients 1,464 M€ (46%); collectivités 58% of costs; +11 OSMOSE codes vs Corse |
| France | Corse | fre_pdm_2022_2027.pdf | 97 | ✅ | [France/Corse.md](France/Corse.md) | 62 rows: 39 OSMOSE codes (Ch.2 complementary measures) + 23 national regulatory baseline entries (Ch.4 §4.1 + §4.2 A-i through A-xi + B–L); total PDM cost 135.5 M€; major driver: UWWT compliance (231 STEPs, 83% compliant); no nitrate vulnerable zones in Corse; grain: OSMOSE code level analogous to Portugal PTE categories |
| France | Adour-Garonne | PDM 2022-2027 ADOUR GARONNE.pdf | 435 | ✅ | [France/Adour_Garonne.md](France/Adour_Garonne.md) | 60 rows: 37 national referential MC codes (Annexe 2 — GOU×3, ASS×4, IND×6, AGR×7, COL×2, RES×7, MIA×8) + 23 national regulatory baseline entries (Annexe 1 A-L); total PDM cost 3,102 M€ (~517 M€/yr); NOTE: uses Agence de l'eau Adour-Garonne referential codes (GOU/ASS/IND/AGR/COL/RES/MIA), distinct from OSMOSE used in RM/Corse; key pressure: water deficit (structural 1.2 Mm³ by 2050); PARCE ecological continuity 179 M€; agriculture 592 M€ (pesticides + nitrogen) |
| Spain | Ebro | A12_PH3c_091_2023-01_A12_PdM_v01.pdf | 117 | ✅ | [Spain/Ebro.md](Spain/Ebro.md) | 30 rows: 17 IPH Reporting Type rows from Tabla 12.16 (15 active types + Types 8 and 10 with 0 measures) + 12 normative measures (Tabla 12.14) + 1 private initiative (§3.7); Nº Medidas column added; 1,196 total measures, 3,769.53 M€; Type 3 extraction largest by count (136 measures, 1,361 M€); Type 19 largest by cost (34 measures, 925 M€ — irrigation expansion + hydropower); individual measures in Apéndice 12.01 not enumerated |
| Spain | Tajo | pht2227_an13_programamedidas_dic22.pdf | 22 | ✅ | [Spain/Tajo.md](Spain/Tajo.md) | 19 IPH-type rows (Tabla 9, including Types 10, 17, 18 with 0 measures, previously omitted); Nº Medidas column added; 648 active measures total; 3,780 M€ total investment 2022-2027; individual measures in Apéndice 2 (PHWEB) not enumerated |
| Spain | Guadalquivir | PHGuadalquivir_ANEJO11.pdf | 83 | ✅ | [Spain/Guadalquivir.md](Spain/Guadalquivir.md) | REVISED 2026-05-29: 17 IPH-type rows at Tabla 10 grain (condensed from previous 66 sub-type rows); Nº Medidas column added; 830 vivas (active) measures, 2022-2027; Types 8 and 10 = 0 measures; largest growth: Tipo 11 governance (54→99) and Tipo 13 flood prevention (16→45); total register 1,386 |
| Spain | Duero | PHD22-27_120_00_ProgMedidas-v08.pdf | 166 | ✅ | [Spain/Duero.md](Spain/Duero.md) | REVISED 2026-05-29: 17 IPH-type rows at Tabla 34 grain (condensed from previous 37 sub-section rows); Nº Medidas column added; 1,354 total measures, 2,265.38 M€; Tipo 4 morphological largest by count (540 measures — river restoration programme); Tipo 3 extraction largest by investment (60 measures, 821 M€ — irrigation modernisation); Tipo 19 new irrigation (44 measures, 384 M€ — 36 new irrigation schemes 374 M€) |
| USA-Texas | Texas | SWP22-Water-For-Texas-chapter07.pdf + 2022SWP_SWPAmd3_RecommendedProjects.xlsx | 22 | ✅ | [USA-Texas/Texas_chapter07.md](USA-Texas/Texas_chapter07.md) | REVISED 2026-05-29: 14 rows at SWP strategy type grain, sourced from Excel recommended projects list (2,443 unique projects across 16 regional planning groups); Nº Medidas = count of projects per strategy type (overlapping; Municipal conservation 1,000, Groundwater wells and other 520, Other surface water 496, New major reservoir 147, Indirect reuse 146, Conjunctive use 115, Agricultural conservation 111, Aquifer storage and recovery 77, Other direct reuse 71, Industrial conservation 46, Groundwater desalination 38, Direct potable reuse 25, Other strategies 22, Seawater desalination 7); dominant typology: Infrastructure Work (9 of 14 types) |
| Spain | Segura | Anejo_10_Programa_medidas.pdf | 183 | ✅ | [Spain/Segura.md](Spain/Segura.md) | 19 IPH group rows (Tabla 22, including Groups 08 and 18 with 0 measures, previously excluded); Nº Medidas column added; 737 total measures, 3,336 M€; IPH 12 resources largest by cost (74 measures, 1,106 M€ — desalination + water reuse); IPH 14 flood protection second (57 measures, 735 M€); IPH 01 point pollution (235 measures, 595 M€); individual fiches in Annex I not enumerated |
| South Africa | National (NWRS3) | Approved National Water Resource Strategy Third Edition (NWRS3) 2023.pdf | 148 | ✅ | [South_Africa/NWRS3.md](South_Africa/NWRS3.md) | 94 strategic objectives across Ch.4–Ch.17 (§x.4 Strategic Objectives) + Ch.18 (§18.3.1–18.3.7 policy sub-sections); grain = strategic objective level (same as Mexico PHR); source document in English; dominant typologies: Institutional Development (22), Management Action (17), Program (13), Norm (10), Monitoring Action (8), Human Resources Development (7), Education and Awareness Action (7), Study (6), Inspection Action (4), Service (2), Infrastructure Work (1), Registry (1) |
| Spain | Júcar | PHJ2227_Anejo10_PdM_2023_01_24.pdf | 1415 | ✅ | [Spain/Jucar.md](Spain/Jucar.md) | REVISED 2026-05-29: 19 IPH-type rows at Tabla 58 grain (condensed from previous 83 IPH sub-type rows); Nº Medidas column added; 492 total measures, 2,185.616 M€; Types 08, 10, 17, 18 = 0 measures; Tipo 12 resources largest (96 measures, 591.8 M€); Tipo 03 extraction (89 measures, 548.7 M€); Tipo 01 point pollution (108 measures, 426.7 M€); Tipo 07 impact-linked (20 measures, 245.6 M€ — groundwater pump substitution by desalination); Tipo 14 flood protection (18 measures, 194.5 M€) |
| Ireland | National RBMP | Water-Action-Plan-2024_ENG_v5-National.pdf | ~126 | ✅ | [Ireland/Ireland_National.md](Ireland/Ireland_National.md) | 151 actions at individual action row level (Chapter 9 table, pp.110-126); sections: Actions 1.x–7.x (cross-cutting), Agri 1-12 (agriculture), Hymo 1-9 (hydromorphology), Forestry 1-10, UWW 1-14 (urban wastewater), Urban Runoff 1-8, Domestic WW 1-7, Unknown 1-3, Other 1-3, Peat 1-8, IMQ 1, Drinking Water 1-2, Invasive 1-6, HazChem 1-3, Aqua 1-5, Land-Use 1-2, Coastal Action 1, Action 6.1-6.23, Action 7.1, Econ 1-11; duplicate "repeat" rows omitted; dominant typologies: Management Action, Norm, Inspection Action, Infrastructure Work, Program, Study, Project |
| Lake Chad Basin | Lake Chad Basin (multinational) | Lake-Chad-Basin-Strategic-Action-Programme-SAP-2023-2037.pdf | ~29 | ✅ | [LakeChad/Lake_Chad_Basin.md](LakeChad/Lake_Chad_Basin.md) | 25 Action Area rows (Chapter 3, pp.18-29); 5 EQOs/Objectives: EQO1 water resources management (AA 1.1-1.5), EQO2 biodiversity conservation (AA 2.1-2.6), EQO3 sedimentation/silting (AA 3.1-3.5), EQO4 climate resilience (AA 4.1-4.5), Obj.5 governance (AA 5.1-5.5); multinational (Cameroon, Chad, Niger, Nigeria, CAR); grain: Action Area level (individual numbered actions x.x.x are sub-actions); dominant typologies: Management Action, Program, Project, Institutional Development |
| China | National | chn227042.pdf | 49 | ✅ | [China/China_National_14FYP.md](China/China_National_14FYP.md) | 41 rows at sub-section level within action chapters III–XI; source: "十四五"水安全保障规划 (14th Five-Year Plan for Water Security Guarantee), Dec 2021; planning period 2021–2025 (vision 2035); grain analogous to Mexico PHR líneas de acción; dominant typologies: Infrastructure Work (10), Management Action (8), Norm (6), Institutional Development (5), Program (4), Monitoring Action (2), Study (2), Project (1), Education and Awareness Action (1), Human Resources Development (1), Inspection Action (1) |
| India | Maharashtra | State-Water-Policy-2019.pdf | 21 | ✅ | [India/Maharashtra_State_Water_Policy.md](India/Maharashtra_State_Water_Policy.md) | 32 rows at section/sub-section level (§8.1–§20); source: Maharashtra State Water Policy 2019, Government of Maharashtra Water Resources Department; grain analogous to South Africa NWRS3 strategic objectives; dominant typologies: Management Action (11), Infrastructure Work (4), Program (4), Norm (4), Institutional Development (4), Study (2), Education and Awareness Action (1), Project (1), Monitoring Action (1) |

## Output schema

Each output `.md` file follows this Markdown table schema:

```
| Action (Original) | Action (English) | Typology | Subtypes | Country | Region | Nº Medidas |
|---|---|---|---|---|---|---|
```

- **Action (Original)**: text of the action as it appears in the source PDF (original language).
- **Action (English)**: concise English translation.
- **Typology**: one of the 13 first-order categories in [typology.md](../typology.md).
- **Subtypes**: hierarchical detail (`2nd Order - 3rd Order - 4th Order - 5th Order`). Use `Not applicable` when no clear match exists.
- **Country**: country of the plan.
- **Region**: basin / state / region the plan covers.
- **Nº Medidas**: number of individual measures in that row as reported in the plan's summary table. Use `—` when not available (e.g. plans without measure counts).

## How to add a new plan
1. Drop the PDF in `water/international_plans/{Country}/`.
2. Add a new row to the table above with status `⏳` and the relevant metadata.
3. Resume extraction by asking Claude to "process the next ⏳ plan in PROGRESS.md".

## Operation rules
- **Before** starting a plan, update its row to `🔄 analyzing`.
- **After** finishing, update to `✅ finished` and fill the `Output` column with the relative link (e.g., `[Spain/Ebro.md](Spain/Ebro.md)`).
- For partial extraction, use `⚠️ partial` and describe the pages covered in `Notes`.
- For blocked plans (corrupted PDF, language not understood, unclear scope), use `❌ blocked` and detail in `Notes`.
- The `Notes` column also accepts free-form content: action count, caveats, divergences from the source spreadsheet, etc.

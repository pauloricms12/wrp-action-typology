# International Plans — Action Provenance

Where each international plan's actions were located in its source PDF, with a stable plan **code** for referencing.

Generated from `config/plans_international.json` — edit that file and regenerate.

| Code | Country | Region | Source (table / section) | Doc pages | PDF offset | Type | Rows |
|------|---------|--------|--------------------------|-----------|-----------|------|-----:|
| `AU-CG` | Australia | Victoria — Central & Gippsland | Implementation Plan action tables, Chapters 2–10 (Ch.5 has no implementation actions) | Chapters 2–10 | — | implementation_table | 96 |
| `CN-NAT` | China | National (14th Five-Year Plan) | Action chapters III–XI, sub-section level (一)(二)…; Chapters I–II context and Ch.XI implementation included | Chapters III–XI | — | chapter_sections | 41 |
| `FR-AG` | France | Adour-Garonne | Annexe 2 complementary measures at code level (37 codes: GOU/ASS/IND/AGR/COL/RES/MIA) + Annexe 1 national regulatory baseline A–L (23 entries) | 390-395 | — | pdm_measure_codes | 60 |
| `FR-CO` | France | Corse | Chapter 2 complementary measures at OSMOSE code level (39 codes) + Chapter 4 socle réglementaire national (23 entries: §4.1 + §4.2 A-i…L) | Chapter 2 + Chapter 4 | — | pdm_measure_codes | 62 |
| `FR-RM` | France | Rhône-Méditerranée | Chapter 2 complementary measures at OSMOSE code level (50 codes across 6 domains) + Chapter 4 national regulatory baseline (23 entries) | Chapter 2 + Chapter 4 | — | pdm_measure_codes | 73 |
| `IN-MH` | India | Maharashtra | State Water Policy sections §8.1–§20 (sections 1–7 are background, not extracted) | §8–§20 | — | policy_sections | 32 |
| `IE-NAT` | Ireland | National | Chapter 9 — List of Actions (numbered action table; duplicate 'repeat' rows omitted) | 110-126 | — | action_list_table | 153 (doc: 151) |
| `LCB` | Lake Chad Basin | Lake Chad Basin (multinational) | Chapter 3 Strategic Action Programme — 25 Action Areas across EQOs 1–4 + cross-cutting Objective 5 (Governance) | 18-29 | -5 (doc pages 13-23) | strategic_objectives | 26 |
| `MX-RHA7` | Mexico | RHA VII — Cuencas Centrales | Annex X.1 'Cartera de Proyectos', Tablas 10.1.1–10.6.1 (línea de acción level; individual projects not enumerated) | 94-120 | — | annex_tables | 105 (doc: 97) |
| `PT-MAD` | Portugal | Madeira (RH10) | Quadro 1 — 61 measures organised by 8 thematic areas (AT1–AT8) | S-7 to S-11 | — | measure_table | 61 |
| `PT-RH3` | Portugal | RH3 Douro | Quadro 2.6 — 37 PTE programme categories (standard national WFD measure-programme framework; Parte 1 reviews the 2nd cycle only) | 44 | — | pte_programme_table | 45 |
| `ZA-NAT` | South Africa | National (NWRS3) | Strategic Objectives (§x.4) per action chapter Ch.4–Ch.17 + Ch.18 policy-objective sub-sections §18.3.1–18.3.7 | Ch.4–Ch.18 | — | strategic_objectives | 109 (doc: 94) |
| `ES-DUE` | Spain | Duero | Anejo 12 Programa de Medidas — Tabla 34 IPH measure types (17 rows) + Tabla 19 normative measures (11); individual measures in PHWeb/MÍRAME-IDEDuero, not enumerated | 152; 130-131 | — | iph_measure_type_table | 17 |
| `ES-EBR` | Spain | Ebro | Anejo 12 Programa de Medidas — Tabla 12.16 reporting types + 12 normative measures (Tabla 12.14/19) + 1 private initiative (§3.7); full list in Apéndice 12.01, not enumerated | 56; 130-131 | +4 | iph_measure_type_table | 30 |
| `ES-GUA` | Spain | Guadalquivir | Anejo 11 Programa de Medidas — Tabla 10 IPH measure types (17 rows; Types 8 and 10 = 0); measures stored in PHWeb, not enumerated | 25 | — | iph_measure_type_table | 17 |
| `ES-JUC` | Spain | Júcar | Anejo 10 Programa de Medidas — Tabla 58 IPH measure types (19 rows; Types 08/10/17/18 = 0); 08Mxxxx projects in Apéndices 1–4, not enumerated | 163 | — | iph_measure_type_table | 19 |
| `ES-SEG` | Spain | Segura | Anejo X Programa de Medidas — Tabla 22 IPH groups (19 rows; groups 08 and 18 = 0) + Tabla 3 descriptions; fiches in Annex I, not enumerated | 144; 62-65 | — | iph_measure_type_table | 19 |
| `ES-TAJ` | Spain | Tajo | Anejo 13 Programa de Medidas — Tabla 9 IPH measure types (Types 10/17/18 = 0); 648 active measures in Apéndice 2 via PHWEB, not enumerated | 16 | — | iph_measure_type_table | 19 |
| `US-TX` | USA-Texas | Texas (State Water Plan, ch.7) | 2022SWP_SWPAmd3_RecommendedProjects.xlsx — columns 'Project' and 'Project related water management strategy types' (14 strategy types; Nº Medidas = project count per type; 2,443 unique projects) | Chapter 7 | — | strategy_type_spreadsheet | 14 |

**`reference_type` vocabulary:** `implementation_table` · `chapter_sections` · `policy_sections` · `action_list_table` · `annex_tables` · `pdm_measure_codes` · `iph_measure_type_table` · `measure_table` · `pte_programme_table` · `strategic_objectives` · `strategy_type_spreadsheet`

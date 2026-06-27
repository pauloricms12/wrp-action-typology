"""
pipeline_utils.py
─────────────────────────────────────────────────────────────────────────────
Shared helpers for the three extraction/classification scripts
(extract_states.py, extract_basins.py, extract_international.py).

Responsibilities:
  * resolve repository paths (typology/, prompts/, config/, data/)
  * read the API key from the environment (never hardcoded)
  * load the bilingual typology schema (PT or EN)
  * load and fill a prompt template via simple {TOKEN} replacement
  * upload a PDF to the Gemini Files API, wait for processing, generate, clean up

The typology schema is kept in both languages so that classification is
consistent regardless of the prompt language:
    typology/typology_pt_table.md  +  typology/typology_pt_text.md   (origin = brazilian)
    typology/typology_en_table.md  +  typology/typology_en_text.md   (origin = international)
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from io import StringIO
from pathlib import Path

import google.generativeai as genai
import pandas as pd

# ── Repository layout ────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
TYPOLOGY_DIR = ROOT / "typology"
PROMPTS_DIR = ROOT / "prompts"
CONFIG_DIR = ROOT / "config"
DATA_DIR = ROOT / "data"

MODEL_NAME = "gemini-2.5-pro"


# ── Credentials ──────────────────────────────────────────────────────────────
def configure_api() -> None:
    """Configure the Gemini client from the GEMINI_API_KEY environment variable.

    The key MUST be provided via the environment (e.g. `export GEMINI_API_KEY=...`)
    — it is never stored in the source code.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "The GEMINI_API_KEY environment variable is not set. "
            "Export it first, e.g.  export GEMINI_API_KEY='your-key'"
        )
    genai.configure(api_key=api_key)


def get_model(model_name: str = MODEL_NAME) -> "genai.GenerativeModel":
    return genai.GenerativeModel(model_name)


# ── Typology + prompt loading ────────────────────────────────────────────────
def load_typology(language: str) -> tuple[str, str]:
    """Return (typology_text, typology_table) for 'pt' or 'en'."""
    text = (TYPOLOGY_DIR / f"typology_{language}_text.md").read_text(encoding="utf-8")
    table = (TYPOLOGY_DIR / f"typology_{language}_table.md").read_text(encoding="utf-8")
    return text, table


def load_prompt_template(language: str) -> str:
    """Return the raw prompt template for 'pt' or 'en'."""
    return (PROMPTS_DIR / f"prompt_{language}.txt").read_text(encoding="utf-8")


def fill_prompt(template: str, **tokens: str) -> str:
    """Fill a prompt template by replacing {TOKEN} placeholders.

    Uses plain str.replace (not str.format) so that literal braces in the
    typology tables/text do not break formatting.
    """
    out = template
    for key, value in tokens.items():
        out = out.replace("{" + key + "}", str(value))
    return out


def load_config(name: str) -> dict:
    """Load a config/*.json file, dropping the leading '_meta' block."""
    data = json.loads((CONFIG_DIR / name).read_text(encoding="utf-8"))
    data.pop("_meta", None)
    return data


# ── Gemini call (upload → wait → generate → cleanup) ─────────────────────────
def extract_table(model, pdf_path: str | Path, prompt: str,
                  display_name: str | None = None,
                  rate_limit_seconds: int = 20) -> str | None:
    """Upload `pdf_path`, run `prompt` against it, return the model's text.

    Mirrors the original notebook logic: poll while the file is PROCESSING,
    generate, then delete the uploaded file reference and pause to respect
    the API rate limits.
    """
    pdf_path = str(pdf_path)
    display_name = display_name or Path(pdf_path).name
    uploaded_file = None
    try:
        print(f"Uploading file: {display_name} ...")
        uploaded_file = genai.upload_file(path=pdf_path, display_name=display_name)
        print(f"  uploaded: {uploaded_file.display_name}")

        while uploaded_file.state.name == "PROCESSING":
            print(".", end="", flush=True)
            time.sleep(2)
            uploaded_file = genai.get_file(uploaded_file.name)

        if uploaded_file.state.name == "FAILED":
            raise ValueError("Google AI failed to process the file.")

        print("\nSending prompt to Gemini ...")
        response = model.generate_content([prompt, uploaded_file])

        if response and hasattr(response, "text"):
            return response.text
        print("The API did not return a valid text response.")
        print("Feedback:", getattr(response, "prompt_feedback", None))
        return None
    finally:
        if uploaded_file:
            try:
                genai.delete_file(uploaded_file.name)
                print("File reference deleted.")
            except Exception:
                pass
        print(f"Pausing {rate_limit_seconds}s to respect API rate limits ...")
        time.sleep(rate_limit_seconds)


def clean_markdown_table(markdown_content: str, header_hints: list[str]) -> str:
    """Trim everything before the first table header and strip code fences."""
    for hint in header_hints:
        if hint in markdown_content:
            markdown_content = markdown_content[markdown_content.find(hint):]
            break
    return markdown_content.replace("```markdown", "").replace("```", "").strip() + "\n"


# ── Consolidation: per-plan Markdown tables → DataFrame / Excel ───────────────
def md_table_to_df(md_path: str | Path, prefer_pandoc: bool = True) -> pd.DataFrame:
    """Parse a per-plan Markdown action table into a DataFrame.

    Primary path (matches the paper's Methods): Markdown -> HTML via Pandoc ->
    pandas.read_html. Falls back to a direct pipe-table parse with
    pandas.read_csv when Pandoc is unavailable or yields no table.
    """
    md_path = Path(md_path)
    if prefer_pandoc:
        try:
            html = subprocess.run(
                ["pandoc", str(md_path), "-t", "html", "--standalone"],
                check=True, capture_output=True, text=True,
            ).stdout
            tables = pd.read_html(StringIO(html))
            if tables:
                return pd.concat(tables, ignore_index=True)
        except (FileNotFoundError, subprocess.CalledProcessError, ValueError):
            pass  # fall through to the CSV-based parser

    # Fallback: strip Markdown separator rows ("---") and read the pipe table.
    with open(md_path, "r", encoding="utf-8") as fh:
        md_table = "".join(line for line in fh if "---" not in line)
    df = pd.read_csv(StringIO(md_table), sep="|").dropna(axis=1, how="all")
    df.columns = df.columns.str.strip()
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].str.strip()
    return df


def consolidate_to_excel(input_dir: str | Path, output_xlsx: str | Path,
                         prefer_pandoc: bool = True) -> dict[str, pd.DataFrame]:
    """Consolidate every *.md table in `input_dir` into a multi-sheet Excel file.

    Each plan becomes one sheet (named after the file, truncated to Excel's
    31-character limit). Returns the {sheet_name: DataFrame} mapping.
    """
    input_dir = Path(input_dir)
    output_xlsx = Path(output_xlsx)
    output_xlsx.parent.mkdir(parents=True, exist_ok=True)

    sheets: dict[str, pd.DataFrame] = {}
    for md_file in sorted(input_dir.glob("*.md")):
        name = md_file.stem
        print(f"Processing {md_file.name} ...")
        try:
            sheets[name] = md_table_to_df(md_file, prefer_pandoc=prefer_pandoc)
        except Exception as e:
            print(f"  error: {e}")

    if sheets:
        with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
            for name, df in sheets.items():
                df.to_excel(writer, sheet_name=name[:31], index=False)
        print(f"\nSaved {len(sheets)} sheets -> {output_xlsx}")
    else:
        print("\nNo valid tables found; nothing written.")
    return sheets

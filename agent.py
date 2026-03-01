#!/usr/bin/env python3
"""
Gemini-powered Data Cleaning & Validation Agent.
Loads CSV, detects issues, generates cleaning plan and executable Pandas code.
"""

import os
import sys
from pathlib import Path

import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    print("Error: GEMINI_API_KEY not set. Create .env from .env.example and add your key.")
    sys.exit(1)

genai.configure(api_key=API_KEY)


def _load_system_prompt() -> str:
    path = Path(__file__).parent / "prompts" / "system_prompt.txt"
    if path.exists():
        return path.read_text().strip()
    return (
        "You are a senior data quality engineer. Output deterministic, actionable "
        "Pandas code. Use structured Markdown: Data Quality Summary, Detected Issues, "
        "Impact Assessment, Cleaning Strategy, Executable Code, Recommendations."
    )


def _collect_dataset_context(df: pd.DataFrame) -> str:
    """Build deterministic context string for the model."""
    lines = []
    lines.append("## Schema")
    for col in df.columns:
        dtype = str(df[col].dtype)
        nulls = int(df[col].isna().sum())
        lines.append(f"  - {col}: {dtype}, nulls={nulls}")
    lines.append("")
    lines.append("## Sample rows (head + tail)")
    lines.append(df.head(10).to_string())
    lines.append("")
    lines.append(df.tail(5).to_string())
    lines.append("")
    lines.append("## Basic stats")
    lines.append(df.describe(include="all").fillna("").to_string())
    return "\n".join(lines)


def analyze_dataset(csv_path: str | Path) -> str:
    """
    Load CSV, send context to Gemini, return structured analysis and cleaning code.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")

    df = pd.read_csv(path)
    context = _collect_dataset_context(df)
    system_prompt = _load_system_prompt()
    model = genai.GenerativeModel(
        "gemini-1.5-pro",
        system_instruction=system_prompt,
    )

    user_prompt = f"""
Analyze this dataset and produce a full Data Quality Report with executable Pandas code.

Dataset path (for reference): {path.name}

{context}

Inspect for:
- Missing values (count per column)
- Invalid data types (expected vs actual)
- Outliers (IQR method: Q1, Q3, bounds = Q1 - 1.5*IQR, Q3 + 1.5*IQR)
- Duplicate rows

Output all sections in the structure defined in your system instructions.
"""

    response = model.generate_content(
        user_prompt,
        generation_config={
            "temperature": 0.2,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 8192,
        },
    )
    return response.text


def main():
    default_csv = Path(__file__).parent / "sample_data" / "raw_data.csv"
    csv_path = sys.argv[1] if len(sys.argv) > 1 else default_csv
    result = analyze_dataset(csv_path)
    print(result)


if __name__ == "__main__":
    main()

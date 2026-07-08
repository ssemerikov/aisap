"""
Export the anonymized, analysis-ready survey dataset as a supplementary CSV.

This produces the reviewer-facing data file for the double-anonymous revision:
  - loads the parsed dataframe (Ukrainian responses already translated/encoded);
  - DROPS the `timestamp` column (potentially identifying);
  - DROPS the raw Ukrainian free-text multi-select columns whose binary-expanded
    English indicator columns already exist (keeping the derived indicators);
  - adds the derived `corruption_definition_breadth` (row sum of the five
    corruption_definition_* binaries);
  - writes UTF-8 CSV to supplementary/anonymized_dataset.csv.

Run from repo root:  python -m aisap.export_supplementary
"""
from pathlib import Path

from aisap.src.ingestion.parser import load_survey_data

# Repo root = parent of the aisap/ package directory.
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "supplementary"
OUT_CSV = OUT_DIR / "anonymized_dataset.csv"

# The five binary corruption-definition indicators summed into the breadth score.
DEF_ITEMS = [
    "corruption_definition_bribery",
    "corruption_definition_abuse_of_power",
    "corruption_definition_nepotism",
    "corruption_definition_extortion",
    "corruption_definition_gift_giving",
]

# Raw Ukrainian multi-select text columns to drop *iff* their expanded
# English indicator columns (prefix "{col}_") are present in the dataframe.
RAW_MULTISELECT = [
    "discrimination_type",
    "discrimination_form",
    "corruption_definition",
    "corruption_context",
]


def main():
    df, report = load_survey_data()
    print(f"[load] parsed {len(df)} rows x {len(df.columns)} columns")

    # Derived variable: definitional breadth (0-5).
    df["corruption_definition_breadth"] = df[DEF_ITEMS].sum(axis=1)

    # Columns to drop.
    to_drop = []
    if "timestamp" in df.columns:
        to_drop.append("timestamp")

    for col in RAW_MULTISELECT:
        if col not in df.columns:
            continue
        has_indicators = any(
            c != col and c.startswith(f"{col}_") for c in df.columns
        )
        if has_indicators:
            to_drop.append(col)
        else:
            print(f"[warn] {col} kept: no expanded indicator columns found")

    df_out = df.drop(columns=to_drop)
    print(f"[drop] removed {len(to_drop)} columns: {to_drop}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df_out.to_csv(OUT_CSV, index=False, encoding="utf-8")

    # Confirmations.
    assert len(df_out) == 479, f"expected 479 rows, got {len(df_out)}"
    assert "timestamp" not in df_out.columns, "timestamp leaked into output"
    for col in RAW_MULTISELECT:
        assert col not in df_out.columns, f"raw multi-select {col} leaked into output"

    print(f"[ok] wrote {OUT_CSV}")
    print(f"[ok] rows = {len(df_out)}  (479 expected)")
    print(f"[ok] final column count = {len(df_out.columns)}")
    print("[ok] final columns:")
    for c in df_out.columns:
        print(f"       {c}")
    return df_out


if __name__ == "__main__":
    main()

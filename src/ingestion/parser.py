"""
Ukrainian Survey Data Parser
Loads Excel data and translates Ukrainian responses to English
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class IngestionReport:
    """Report of data ingestion process"""
    file_path: str
    raw_rows: int
    valid_rows: int
    columns_found: int
    missing_rates: Dict[str, float] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


class UkrainianSurveyParser:
    """
    Parser for Ukrainian survey data with translation to English.
    """

    def __init__(self, codebook_path: Optional[Path] = None):
        """Initialize parser with codebook"""
        if codebook_path is None:
            # Default path relative to this file
            codebook_path = Path(__file__).parent.parent.parent / "config" / "variable_codebook.yaml"

        self.codebook = self._load_codebook(codebook_path)
        self.variables = self.codebook.get('variables', {})

    def _load_codebook(self, path: Path) -> dict:
        """Load codebook from YAML file"""
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def parse(self, file_path: Path) -> Tuple[pd.DataFrame, IngestionReport]:
        """
        Parse Excel file and return cleaned DataFrame with English column names.

        Returns:
            Tuple of (DataFrame, IngestionReport)
        """
        logger.info(f"Loading data from {file_path}")

        # Load Excel file
        df_raw = pd.read_excel(file_path)

        # Create report
        report = IngestionReport(
            file_path=str(file_path),
            raw_rows=len(df_raw),
            valid_rows=0,
            columns_found=len(df_raw.columns)
        )

        # Drop rows without timestamp (empty responses)
        timestamp_col = df_raw.columns[0]
        df = df_raw.dropna(subset=[timestamp_col]).copy()
        report.valid_rows = len(df)

        logger.info(f"Valid responses: {report.valid_rows} / {report.raw_rows}")

        # Rename columns to English
        df = self._rename_columns(df)

        # Encode variables
        df = self._encode_variables(df)

        # Calculate missing rates
        for col in df.columns:
            missing_rate = df[col].isna().mean()
            report.missing_rates[col] = missing_rate

        return df, report

    def _rename_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Rename Ukrainian columns to English using codebook"""
        column_mapping = {}

        for var_name, var_config in self.variables.items():
            col_idx = var_config.get('column_index')
            if col_idx is not None and col_idx < len(df.columns):
                original_col = df.columns[col_idx]
                english_name = var_config.get('english_name', var_name)
                column_mapping[original_col] = english_name

        # Apply renaming
        df = df.rename(columns=column_mapping)

        # Drop unnamed columns
        df = df.loc[:, ~df.columns.str.startswith('Unnamed')]

        return df

    def _encode_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode Ukrainian responses to English/numeric values"""
        df = df.copy()

        for var_name, var_config in self.variables.items():
            english_name = var_config.get('english_name', var_name)

            if english_name not in df.columns:
                continue

            var_type = var_config.get('type')

            if var_type == 'binary':
                df = self._encode_binary(df, english_name, var_config)
            elif var_type == 'categorical':
                df = self._encode_categorical(df, english_name, var_config)
            elif var_type == 'ordinal':
                df = self._encode_ordinal(df, english_name, var_config)
            elif var_type == 'multiple_response':
                df = self._encode_multiple_response(df, english_name, var_config)
            elif var_type == 'continuous':
                df[english_name] = pd.to_numeric(df[english_name], errors='coerce')

        return df

    def _encode_binary(self, df: pd.DataFrame, col: str, config: dict) -> pd.DataFrame:
        """Encode binary variables"""
        values = config.get('values', {})
        if values:
            mapping = {k: v for k, v in values.items()}
            df[col] = df[col].map(mapping)
        return df

    def _encode_categorical(self, df: pd.DataFrame, col: str, config: dict) -> pd.DataFrame:
        """Encode categorical variables to English labels and numeric codes"""
        categories = config.get('categories', [])
        if categories:
            # Create mappings
            mapping_english = {}
            mapping_code = {}
            for cat in categories:
                original = cat.get('original', '')
                english = cat.get('english', '')
                code = cat.get('code')
                if original:
                    if english:
                        mapping_english[original] = english
                    if code is not None:
                        mapping_code[original] = code

            # Apply mappings - create both English label and numeric code columns
            if mapping_english:
                df[f"{col}_english"] = df[col].map(mapping_english)
            if mapping_code:
                # For gender specifically, replace the original column with numeric
                if col == 'gender':
                    df[col] = df[col].map(mapping_code)
                else:
                    df[f"{col}_code"] = df[col].map(mapping_code)

        return df

    def _encode_ordinal(self, df: pd.DataFrame, col: str, config: dict) -> pd.DataFrame:
        """Encode ordinal variables to numeric codes"""
        categories = config.get('categories', [])
        if categories:
            mapping_code = {}
            mapping_english = {}
            for cat in categories:
                original = cat.get('original', '')
                code = cat.get('code')
                english = cat.get('english', '')
                if original:
                    mapping_code[original] = code
                    mapping_english[original] = english

            df[f"{col}_code"] = df[col].map(mapping_code)
            df[f"{col}_english"] = df[col].map(mapping_english)

        return df

    def _encode_multiple_response(self, df: pd.DataFrame, col: str, config: dict) -> pd.DataFrame:
        """Expand multiple response variables into binary indicators"""
        categories = config.get('categories', [])
        delimiter = config.get('delimiter', ', ')

        for cat in categories:
            original = cat.get('original', '')
            english = cat.get('english', '')

            if original and english:
                # Create binary indicator column
                indicator_col = f"{col}_{english}"
                df[indicator_col] = df[col].apply(
                    lambda x: 1 if pd.notna(x) and original in str(x) else 0
                )

        return df

    def get_english_labels(self, variable: str) -> Dict[str, str]:
        """Get Ukrainian to English label mapping for a variable"""
        var_config = self.variables.get(variable, {})
        categories = var_config.get('categories', [])

        mapping = {}
        for cat in categories:
            original = cat.get('original', '')
            english = cat.get('english', '')
            if original and english:
                mapping[original] = english

        return mapping


def load_survey_data(data_path: Optional[Path] = None) -> Tuple[pd.DataFrame, IngestionReport]:
    """
    Convenience function to load and parse survey data.

    Args:
        data_path: Path to Excel file. If None, uses default.

    Returns:
        Tuple of (DataFrame, IngestionReport)
    """
    if data_path is None:
        # Default path
        data_path = Path(__file__).parent.parent.parent.parent / "data" / "2025_Урегулювання конфліктних ситуацій.xlsx"

    parser = UkrainianSurveyParser()
    return parser.parse(data_path)


if __name__ == "__main__":
    # Test the parser
    df, report = load_survey_data()
    print(f"\nLoaded {report.valid_rows} valid responses")
    print(f"\nColumns: {list(df.columns)}")
    print(f"\nFirst 5 rows:\n{df.head()}")

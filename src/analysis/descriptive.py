"""
Descriptive Statistics Module
Generates publication-ready descriptive statistics with confidence intervals
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class PrevalenceResult:
    """Result container for prevalence estimation"""
    variable: str
    n: int
    count: int
    prevalence: float
    ci_low: float
    ci_high: float
    method: str = "wilson"

    def to_dict(self) -> dict:
        return {
            'Variable': self.variable,
            'N': self.n,
            'n': self.count,
            'Prevalence (%)': f"{self.prevalence * 100:.1f}",
            '95% CI': f"[{self.ci_low * 100:.1f}, {self.ci_high * 100:.1f}]"
        }


@dataclass
class DescriptiveResult:
    """Container for all descriptive results"""
    sample_characteristics: pd.DataFrame
    prevalence_estimates: List[PrevalenceResult]
    frequency_tables: Dict[str, pd.DataFrame]
    summary_statistics: Dict[str, Any]


class DescriptiveAnalyzer:
    """
    Generate publication-ready descriptive statistics.
    """

    def __init__(self, confidence_level: float = 0.95):
        self.confidence_level = confidence_level
        self.alpha = 1 - confidence_level

    def analyze(self, df: pd.DataFrame) -> DescriptiveResult:
        """
        Run complete descriptive analysis.
        """
        # Sample characteristics (Table 1)
        sample_chars = self._generate_sample_characteristics(df)

        # Prevalence estimates for key outcomes
        prevalences = self._calculate_prevalences(df)

        # Frequency tables for categorical variables
        freq_tables = self._generate_frequency_tables(df)

        # Summary statistics
        summary = self._calculate_summary_statistics(df)

        return DescriptiveResult(
            sample_characteristics=sample_chars,
            prevalence_estimates=prevalences,
            frequency_tables=freq_tables,
            summary_statistics=summary
        )

    def _generate_sample_characteristics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate Table 1: Sample Characteristics"""
        rows = []

        # Sample size
        rows.append({
            'Characteristic': 'Total sample',
            'N': len(df),
            '%': '100.0'
        })

        # Gender
        if 'gender' in df.columns:
            gender_counts = df['gender'].value_counts()
            gender_map = {0: 'Female', 1: 'Male'}
            for code, label in gender_map.items():
                if code in gender_counts.index:
                    n = gender_counts[code]
                    pct = n / len(df) * 100
                    rows.append({
                        'Characteristic': f'Gender: {label}',
                        'N': n,
                        '%': f'{pct:.1f}'
                    })

        # Age
        if 'age' in df.columns:
            age_valid = df['age'].dropna()
            rows.append({
                'Characteristic': f'Age, M (SD)',
                'N': f'{age_valid.mean():.1f} ({age_valid.std():.1f})',
                '%': f'Range: {age_valid.min():.0f}-{age_valid.max():.0f}'
            })

            # Age groups
            df_temp = df.copy()
            df_temp['age_group'] = pd.cut(
                df_temp['age'],
                bins=[0, 20, 25, 35, 100],
                labels=['17-20', '21-25', '26-35', '36+']
            )
            for group in ['17-20', '21-25', '26-35', '36+']:
                n = (df_temp['age_group'] == group).sum()
                if n > 0:
                    pct = n / len(df) * 100
                    rows.append({
                        'Characteristic': f'Age group: {group}',
                        'N': n,
                        '%': f'{pct:.1f}'
                    })

        return pd.DataFrame(rows)

    def _calculate_prevalences(self, df: pd.DataFrame) -> List[PrevalenceResult]:
        """Calculate prevalence with Wilson score confidence intervals"""
        prevalences = []

        # Key binary outcomes
        binary_vars = [
            ('discrimination_experienced', 'Discrimination experienced'),
            ('sexual_harassment', 'Sexual harassment experienced'),
            ('corruption_justified', 'Corruption sometimes justified'),
        ]

        for var, label in binary_vars:
            if var in df.columns:
                result = self.prevalence_with_ci(df[var], label)
                if result:
                    prevalences.append(result)

        # Corruption definition items
        corruption_items = [
            ('corruption_definition_bribery', 'Bribery'),
            ('corruption_definition_abuse_of_power', 'Abuse of power'),
            ('corruption_definition_nepotism', 'Nepotism'),
            ('corruption_definition_extortion', 'Extortion'),
            ('corruption_definition_gift_giving', 'Gift giving'),
        ]

        for var, label in corruption_items:
            if var in df.columns:
                result = self.prevalence_with_ci(df[var], f'Corruption definition: {label}')
                if result:
                    prevalences.append(result)

        return prevalences

    def prevalence_with_ci(
            self,
            series: pd.Series,
            label: str,
            method: str = 'wilson'
    ) -> Optional[PrevalenceResult]:
        """
        Calculate prevalence with confidence interval.

        Uses Wilson score interval (recommended for small samples and extreme proportions).
        """
        series = series.dropna()
        n = len(series)
        if n == 0:
            return None

        x = series.sum()
        p = x / n

        z = stats.norm.ppf(1 - self.alpha / 2)

        if method == 'wilson':
            # Wilson score interval
            denominator = 1 + z ** 2 / n
            center = (p + z ** 2 / (2 * n)) / denominator
            margin = (z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2))) / denominator
            ci_low = max(0, center - margin)
            ci_high = min(1, center + margin)
        else:
            # Wald interval (for comparison)
            se = np.sqrt(p * (1 - p) / n)
            ci_low = max(0, p - z * se)
            ci_high = min(1, p + z * se)

        return PrevalenceResult(
            variable=label,
            n=int(n),
            count=int(x),
            prevalence=p,
            ci_low=ci_low,
            ci_high=ci_high,
            method=method
        )

    def _generate_frequency_tables(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """Generate frequency tables for categorical variables"""
        tables = {}

        # Help source
        if 'help_source_code' in df.columns:
            freq = df['help_source_code'].value_counts().reset_index()
            freq.columns = ['Category', 'N']
            freq['%'] = (freq['N'] / freq['N'].sum() * 100).round(1)
            tables['help_source'] = freq

        # Corruption association
        if 'corruption_association_code' in df.columns:
            freq = df['corruption_association_code'].value_counts().reset_index()
            freq.columns = ['Category', 'N']
            freq['%'] = (freq['N'] / freq['N'].sum() * 100).round(1)
            tables['corruption_association'] = freq

        # Grading bias
        if 'grading_bias_english' in df.columns:
            freq = df['grading_bias_english'].value_counts().reset_index()
            freq.columns = ['Category', 'N']
            freq['%'] = (freq['N'] / freq['N'].sum() * 100).round(1)
            tables['grading_bias'] = freq

        # Anti-corruption attitude
        if 'anticorruption_attitude_english' in df.columns:
            freq = df['anticorruption_attitude_english'].value_counts().reset_index()
            freq.columns = ['Category', 'N']
            freq['%'] = (freq['N'] / freq['N'].sum() * 100).round(1)
            tables['anticorruption_attitude'] = freq

        return tables

    def _calculate_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate summary statistics"""
        summary = {
            'n_total': len(df),
            'n_male': (df['gender'] == 1).sum() if 'gender' in df.columns else None,
            'n_female': (df['gender'] == 0).sum() if 'gender' in df.columns else None,
            'age_mean': df['age'].mean() if 'age' in df.columns else None,
            'age_sd': df['age'].std() if 'age' in df.columns else None,
            'age_median': df['age'].median() if 'age' in df.columns else None,
        }

        # Prevalence rates
        if 'discrimination_experienced' in df.columns:
            summary['discrimination_rate'] = df['discrimination_experienced'].mean()
        if 'sexual_harassment' in df.columns:
            summary['harassment_rate'] = df['sexual_harassment'].mean()
        if 'corruption_justified' in df.columns:
            summary['corruption_justified_rate'] = df['corruption_justified'].mean()

        return summary


def run_descriptive_analysis(df: pd.DataFrame) -> DescriptiveResult:
    """
    Convenience function to run descriptive analysis.
    """
    analyzer = DescriptiveAnalyzer()
    return analyzer.analyze(df)


if __name__ == "__main__":
    # Test with sample data
    from aisap.src.ingestion.parser import load_survey_data

    df, _ = load_survey_data()
    results = run_descriptive_analysis(df)

    print("\n=== SAMPLE CHARACTERISTICS ===")
    print(results.sample_characteristics)

    print("\n=== PREVALENCE ESTIMATES ===")
    for p in results.prevalence_estimates:
        print(f"{p.variable}: {p.prevalence * 100:.1f}% (95% CI [{p.ci_low * 100:.1f}%, {p.ci_high * 100:.1f}%])")

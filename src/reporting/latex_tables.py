"""
LaTeX Table Generator
Creates publication-ready LaTeX tables for academic papers
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class LaTeXTableGenerator:
    """
    Generate publication-ready LaTeX tables.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or Path("outputs/tables")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def table_sample_characteristics(
            self,
            df: pd.DataFrame,
            filename: str = "table1_sample_characteristics"
    ) -> str:
        """
        Generate Table 1: Sample Characteristics.
        """
        rows = []

        # Total sample
        n_total = len(df)

        # Gender
        n_male = (df['gender'] == 1).sum() if 'gender' in df.columns else None
        n_female = (df['gender'] == 0).sum() if 'gender' in df.columns else None

        # Age statistics
        age_mean = df['age'].mean() if 'age' in df.columns else None
        age_sd = df['age'].std() if 'age' in df.columns else None
        age_median = df['age'].median() if 'age' in df.columns else None
        age_range = (df['age'].min(), df['age'].max()) if 'age' in df.columns else None

        latex = r"""
\begin{table}[htbp]
\centering
\caption{Sample Characteristics (N = """ + str(n_total) + r""")}
\label{tab:sample_characteristics}
\begin{tabular}{lcc}
\hline
\textbf{Characteristic} & \textbf{n} & \textbf{\%} \\
\hline
\multicolumn{3}{l}{\textit{Gender}} \\
\quad Male & """ + str(n_male) + r""" & """ + f"{n_male / n_total * 100:.1f}" + r""" \\
\quad Female & """ + str(n_female) + r""" & """ + f"{n_female / n_total * 100:.1f}" + r""" \\
\hline
\multicolumn{3}{l}{\textit{Age}} \\
\quad Mean (SD) & \multicolumn{2}{c}{""" + f"{age_mean:.1f} ({age_sd:.1f})" + r"""} \\
\quad Median & \multicolumn{2}{c}{""" + f"{age_median:.0f}" + r"""} \\
\quad Range & \multicolumn{2}{c}{""" + f"{age_range[0]:.0f}--{age_range[1]:.0f}" + r"""} \\
\hline
\end{tabular}
\end{table}
"""

        # Save to file
        filepath = self.output_dir / f"{filename}.tex"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex)

        logger.info(f"Saved Table 1 to {filepath}")
        return latex

    def table_prevalence(
            self,
            prevalences: List,  # List of PrevalenceResult
            filename: str = "table2_prevalence"
    ) -> str:
        """
        Generate Table 2: Prevalence Estimates.
        """
        rows = []
        for p in prevalences:
            row = f"    {p.variable} & {p.n} & {p.count} & {p.prevalence * 100:.1f} & [{p.ci_low * 100:.1f}, {p.ci_high * 100:.1f}] \\\\"
            rows.append(row)

        rows_str = "\n".join(rows)

        latex = r"""
\begin{table}[htbp]
\centering
\caption{Prevalence of Key Outcomes}
\label{tab:prevalence}
\begin{tabular}{lcccc}
\hline
\textbf{Variable} & \textbf{N} & \textbf{n} & \textbf{\%} & \textbf{95\% CI} \\
\hline
""" + rows_str + r"""
\hline
\end{tabular}
\begin{tablenotes}
\small
\item \textit{Note.} CI = Confidence Interval (Wilson score method).
\end{tablenotes}
\end{table}
"""

        filepath = self.output_dir / f"{filename}.tex"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex)

        logger.info(f"Saved Table 2 to {filepath}")
        return latex

    def table_bivariate(
            self,
            chi_results: List,
            t_results: List,
            filename: str = "table3_bivariate"
    ) -> str:
        """
        Generate Table 3: Bivariate Associations.
        """
        rows = []

        # Chi-square results
        for r in chi_results:
            p_str = "< .001" if r.p_value < 0.001 else f"{r.p_value:.3f}"
            row = f"    {r.var1} $\\times$ {r.var2} & $\\chi^2$({r.df}) = {r.chi2:.2f} & {p_str} & {r.cramers_v:.3f} \\\\"
            rows.append(row)

        # T-test results
        for r in t_results:
            p_str = "< .001" if r.p_value < 0.001 else f"{r.p_value:.3f}"
            row = f"    {r.continuous_var} by {r.group_var} & $t$({r.df:.1f}) = {r.t_statistic:.2f} & {p_str} & {r.cohens_d:.3f} \\\\"
            rows.append(row)

        rows_str = "\n".join(rows)

        latex = r"""
\begin{table}[htbp]
\centering
\caption{Bivariate Associations}
\label{tab:bivariate}
\begin{tabular}{lccc}
\hline
\textbf{Association} & \textbf{Test Statistic} & \textbf{p} & \textbf{Effect Size} \\
\hline
""" + rows_str + r"""
\hline
\end{tabular}
\begin{tablenotes}
\small
\item \textit{Note.} Effect sizes: Cramér's V for $\chi^2$ tests, Cohen's d for t-tests.
\end{tablenotes}
\end{table}
"""

        filepath = self.output_dir / f"{filename}.tex"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex)

        logger.info(f"Saved Table 3 to {filepath}")
        return latex

    def table_corruption_definitions(
            self,
            df: pd.DataFrame,
            filename: str = "table4_corruption_definitions"
    ) -> str:
        """
        Generate Table 4: Corruption Definition Endorsement.
        """
        items = [
            ('corruption_definition_bribery', 'Bribery'),
            ('corruption_definition_abuse_of_power', 'Abuse of power'),
            ('corruption_definition_nepotism', 'Nepotism/favoritism'),
            ('corruption_definition_extortion', 'Extortion'),
            ('corruption_definition_gift_giving', 'Gift giving'),
        ]

        rows = []
        for col, label in items:
            if col in df.columns:
                n = df[col].sum()
                pct = df[col].mean() * 100
                row = f"    {label} & {int(n)} & {pct:.1f} \\\\"
                rows.append(row)

        rows_str = "\n".join(rows)
        n_total = len(df)

        latex = r"""
\begin{table}[htbp]
\centering
\caption{Actions Considered Corrupt by Students (N = """ + str(n_total) + r""")}
\label{tab:corruption_definitions}
\begin{tabular}{lcc}
\hline
\textbf{Action} & \textbf{n} & \textbf{\%} \\
\hline
""" + rows_str + r"""
\hline
\end{tabular}
\begin{tablenotes}
\small
\item \textit{Note.} Multiple responses were permitted.
\end{tablenotes}
\end{table}
"""

        filepath = self.output_dir / f"{filename}.tex"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(latex)

        logger.info(f"Saved Table 4 to {filepath}")
        return latex


def generate_all_tables(
        df: pd.DataFrame,
        prevalences: List,
        bivariate_results: Dict,
        output_dir: Optional[Path] = None
) -> Dict[str, str]:
    """
    Generate all LaTeX tables.
    """
    generator = LaTeXTableGenerator(output_dir)
    tables = {}

    # Table 1: Sample characteristics
    tables['sample_characteristics'] = generator.table_sample_characteristics(df)

    # Table 2: Prevalence
    tables['prevalence'] = generator.table_prevalence(prevalences)

    # Table 3: Bivariate
    tables['bivariate'] = generator.table_bivariate(
        bivariate_results.get('chi_square', []),
        bivariate_results.get('t_tests', [])
    )

    # Table 4: Corruption definitions
    tables['corruption_definitions'] = generator.table_corruption_definitions(df)

    return tables


if __name__ == "__main__":
    from aisap.src.ingestion.parser import load_survey_data
    from aisap.src.analysis.descriptive import run_descriptive_analysis
    from aisap.src.analysis.bivariate import run_bivariate_analysis

    df, _ = load_survey_data()
    desc_results = run_descriptive_analysis(df)
    biv_results = run_bivariate_analysis(df)

    tables = generate_all_tables(df, desc_results.prevalence_estimates, biv_results)
    print(f"\nGenerated {len(tables)} tables")

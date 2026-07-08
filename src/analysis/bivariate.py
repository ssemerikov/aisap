"""
Bivariate Analysis Module
Chi-square tests, t-tests, and effect size calculations
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class ChiSquareResult:
    """Result container for chi-square test"""
    var1: str
    var2: str
    chi2: float
    df: int
    p_value: float
    cramers_v: float
    contingency_table: pd.DataFrame
    test_used: str = "chi_square"

    def to_dict(self) -> dict:
        return {
            'Variable 1': self.var1,
            'Variable 2': self.var2,
            'χ²': f'{self.chi2:.2f}',
            'df': self.df,
            'p-value': self._format_p(),
            "Cramér's V": f'{self.cramers_v:.3f}',
            'Test': self.test_used
        }

    def _format_p(self) -> str:
        if self.p_value < 0.001:
            return '< .001'
        return f'{self.p_value:.3f}'


@dataclass
class TTestResult:
    """Result container for t-test"""
    continuous_var: str
    group_var: str
    group_means: Dict[str, float]
    group_sds: Dict[str, float]
    t_statistic: float
    df: float
    p_value: float
    cohens_d: float

    def to_dict(self) -> dict:
        return {
            'Continuous Variable': self.continuous_var,
            'Group Variable': self.group_var,
            't': f'{self.t_statistic:.2f}',
            'df': f'{self.df:.1f}',
            'p-value': self._format_p(),
            "Cohen's d": f'{self.cohens_d:.3f}'
        }

    def _format_p(self) -> str:
        if self.p_value < 0.001:
            return '< .001'
        return f'{self.p_value:.3f}'


class BivariateAnalyzer:
    """
    Bivariate statistical tests with effect sizes.
    """

    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha

    def chi_square_test(
            self,
            df: pd.DataFrame,
            var1: str,
            var2: str,
            use_fisher: bool = False
    ) -> ChiSquareResult:
        """
        Perform chi-square test of independence.

        Args:
            df: DataFrame
            var1: First categorical variable
            var2: Second categorical variable
            use_fisher: Use Fisher's exact test for 2x2 tables

        Returns:
            ChiSquareResult
        """
        # Create contingency table
        contingency = pd.crosstab(df[var1], df[var2])

        # Determine test to use
        if use_fisher and contingency.shape == (2, 2):
            # Fisher's exact test
            odds_ratio, p_value = stats.fisher_exact(contingency)
            chi2 = np.nan
            dof = 1
            test_used = "fisher_exact"
        else:
            # Chi-square test
            chi2, p_value, dof, expected = stats.chi2_contingency(contingency)
            test_used = "chi_square"

        # Calculate Cramér's V
        n = contingency.sum().sum()
        min_dim = min(contingency.shape[0] - 1, contingency.shape[1] - 1)
        if min_dim > 0 and not np.isnan(chi2):
            cramers_v = np.sqrt(chi2 / (n * min_dim))
        else:
            cramers_v = np.nan

        return ChiSquareResult(
            var1=var1,
            var2=var2,
            chi2=chi2,
            df=dof,
            p_value=p_value,
            cramers_v=cramers_v,
            contingency_table=contingency,
            test_used=test_used
        )

    def t_test(
            self,
            df: pd.DataFrame,
            continuous_var: str,
            group_var: str
    ) -> TTestResult:
        """
        Perform independent samples t-test.

        Args:
            df: DataFrame
            continuous_var: Continuous variable to compare
            group_var: Binary grouping variable

        Returns:
            TTestResult
        """
        # Get groups (sorted for deterministic ordering / stable sign of t and d)
        groups = sorted(df[group_var].dropna().unique())
        if len(groups) != 2:
            raise ValueError(f"Group variable must have exactly 2 levels, found {len(groups)}")

        group1_data = df[df[group_var] == groups[0]][continuous_var].dropna()
        group2_data = df[df[group_var] == groups[1]][continuous_var].dropna()

        # Perform t-test (Welch's by default)
        t_stat, p_value = stats.ttest_ind(group1_data, group2_data, equal_var=False)

        # Degrees of freedom (Welch-Satterthwaite)
        n1, n2 = len(group1_data), len(group2_data)
        s1, s2 = group1_data.std(), group2_data.std()
        dof = ((s1 ** 2 / n1 + s2 ** 2 / n2) ** 2 /
               ((s1 ** 2 / n1) ** 2 / (n1 - 1) + (s2 ** 2 / n2) ** 2 / (n2 - 1)))

        # Cohen's d
        pooled_std = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
        cohens_d = (group1_data.mean() - group2_data.mean()) / pooled_std

        return TTestResult(
            continuous_var=continuous_var,
            group_var=group_var,
            group_means={str(groups[0]): group1_data.mean(), str(groups[1]): group2_data.mean()},
            group_sds={str(groups[0]): s1, str(groups[1]): s2},
            t_statistic=t_stat,
            df=dof,
            p_value=p_value,
            cohens_d=cohens_d
        )

    def run_all_bivariate(self, df: pd.DataFrame) -> Dict[str, List]:
        """
        Run all planned bivariate analyses.
        """
        results = {
            'chi_square': [],
            't_tests': []
        }

        # Chi-square tests
        chi_tests = [
            ('gender', 'corruption_justified'),
            ('gender', 'discrimination_experienced'),
        ]

        for var1, var2 in chi_tests:
            if var1 in df.columns and var2 in df.columns:
                try:
                    # Use Fisher's for sparse tables
                    use_fisher = (df[var1].value_counts().min() < 10 or
                                  df[var2].value_counts().min() < 10)
                    result = self.chi_square_test(df, var1, var2, use_fisher=use_fisher)
                    results['chi_square'].append(result)
                except Exception as e:
                    logger.warning(f"Chi-square test failed for {var1} x {var2}: {e}")

        # T-tests
        t_tests = [
            ('age', 'corruption_justified'),
            ('age', 'discrimination_experienced'),
        ]

        for cont_var, group_var in t_tests:
            if cont_var in df.columns and group_var in df.columns:
                try:
                    result = self.t_test(df, cont_var, group_var)
                    results['t_tests'].append(result)
                except Exception as e:
                    logger.warning(f"T-test failed for {cont_var} by {group_var}: {e}")

        return results


def run_bivariate_analysis(df: pd.DataFrame) -> Dict[str, List]:
    """
    Convenience function to run bivariate analysis.
    """
    analyzer = BivariateAnalyzer()
    return analyzer.run_all_bivariate(df)


if __name__ == "__main__":
    from aisap.src.ingestion.parser import load_survey_data

    df, _ = load_survey_data()
    results = run_bivariate_analysis(df)

    print("\n=== CHI-SQUARE TESTS ===")
    for r in results['chi_square']:
        print(r.to_dict())

    print("\n=== T-TESTS ===")
    for r in results['t_tests']:
        print(r.to_dict())

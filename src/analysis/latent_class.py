"""
Latent Class Analysis (LCA) Module
Identifies unobserved subgroups based on response patterns
"""

import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.optimize import minimize
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
import logging
import warnings

logger = logging.getLogger(__name__)


@dataclass
class LCAResult:
    """Results from a single LCA model"""
    n_classes: int
    log_likelihood: float
    n_parameters: int
    aic: float
    bic: float
    entropy: float
    class_proportions: np.ndarray
    item_probabilities: np.ndarray  # shape: (n_classes, n_items)
    posterior_probabilities: np.ndarray  # shape: (n_obs, n_classes)
    class_assignments: np.ndarray
    converged: bool
    n_iterations: int
    item_names: List[str] = field(default_factory=list)

    def class_profiles(self) -> pd.DataFrame:
        """Return item probabilities by class as DataFrame"""
        df = pd.DataFrame(
            self.item_probabilities.T,
            index=self.item_names,
            columns=[f'Class {i+1}' for i in range(self.n_classes)]
        )
        return df


@dataclass
class LCAComparison:
    """Comparison of multiple LCA models"""
    results: List[LCAResult]
    fit_table: pd.DataFrame
    recommended_classes: int
    recommendation_reason: str


class LatentClassAnalyzer:
    """
    Latent Class Analysis using EM algorithm.

    Identifies unobserved subgroups of respondents based on
    patterns of binary indicator responses.
    """

    def __init__(
            self,
            n_init: int = 100,
            max_iter: int = 500,
            tol: float = 1e-6,
            random_state: int = 42
    ):
        self.n_init = n_init
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        np.random.seed(random_state)

    def fit(
            self,
            X: np.ndarray,
            n_classes: int,
            item_names: Optional[List[str]] = None
    ) -> LCAResult:
        """
        Fit LCA model with specified number of classes.

        Parameters:
        -----------
        X : np.ndarray
            Binary indicator matrix (n_obs, n_items)
        n_classes : int
            Number of latent classes
        item_names : List[str], optional
            Names of indicator items

        Returns:
        --------
        LCAResult
        """
        n_obs, n_items = X.shape

        if item_names is None:
            item_names = [f'Item_{i}' for i in range(n_items)]

        best_ll = -np.inf
        best_result = None

        # Multiple random starts to avoid local optima
        for init in range(self.n_init):
            try:
                result = self._fit_single(X, n_classes)
                if result['log_likelihood'] > best_ll:
                    best_ll = result['log_likelihood']
                    best_result = result
            except Exception as e:
                logger.debug(f"Init {init} failed: {e}")
                continue

        if best_result is None:
            raise ValueError("All initializations failed")

        # Calculate fit indices
        n_params = (n_classes - 1) + n_classes * n_items  # class probs + item probs
        aic = -2 * best_ll + 2 * n_params
        bic = -2 * best_ll + n_params * np.log(n_obs)

        # Calculate entropy
        entropy = self._calculate_entropy(best_result['posterior'])

        # Class assignments
        assignments = best_result['posterior'].argmax(axis=1)

        return LCAResult(
            n_classes=n_classes,
            log_likelihood=best_ll,
            n_parameters=n_params,
            aic=aic,
            bic=bic,
            entropy=entropy,
            class_proportions=best_result['class_probs'],
            item_probabilities=best_result['item_probs'],
            posterior_probabilities=best_result['posterior'],
            class_assignments=assignments,
            converged=best_result['converged'],
            n_iterations=best_result['n_iter'],
            item_names=item_names
        )

    def _fit_single(self, X: np.ndarray, n_classes: int) -> dict:
        """Single EM run with random initialization"""
        n_obs, n_items = X.shape

        # Random initialization
        class_probs = np.random.dirichlet(np.ones(n_classes))
        item_probs = np.random.beta(1, 1, size=(n_classes, n_items))
        # Avoid boundary values
        item_probs = np.clip(item_probs, 0.01, 0.99)

        prev_ll = -np.inf
        converged = False

        for iteration in range(self.max_iter):
            # E-step: Calculate posterior class probabilities
            log_likelihood, posterior = self._e_step(X, class_probs, item_probs)

            # Check convergence
            if abs(log_likelihood - prev_ll) < self.tol:
                converged = True
                break
            prev_ll = log_likelihood

            # M-step: Update parameters
            class_probs, item_probs = self._m_step(X, posterior)

        return {
            'log_likelihood': log_likelihood,
            'class_probs': class_probs,
            'item_probs': item_probs,
            'posterior': posterior,
            'converged': converged,
            'n_iter': iteration + 1
        }

    def _e_step(
            self,
            X: np.ndarray,
            class_probs: np.ndarray,
            item_probs: np.ndarray
    ) -> Tuple[float, np.ndarray]:
        """E-step: Calculate posterior class probabilities"""
        n_obs, n_items = X.shape
        n_classes = len(class_probs)

        # Log-likelihood for each observation under each class
        # P(X|class) = prod_j P(x_j|class)^x_j * (1-P(x_j|class))^(1-x_j)
        log_class_likelihood = np.zeros((n_obs, n_classes))

        for k in range(n_classes):
            # Bernoulli log-likelihood
            log_probs = X * np.log(item_probs[k] + 1e-10) + \
                        (1 - X) * np.log(1 - item_probs[k] + 1e-10)
            log_class_likelihood[:, k] = log_probs.sum(axis=1) + np.log(class_probs[k] + 1e-10)

        # Log-sum-exp for numerical stability
        log_marginal = logsumexp(log_class_likelihood, axis=1)
        total_ll = log_marginal.sum()

        # Posterior probabilities
        posterior = np.exp(log_class_likelihood - log_marginal[:, np.newaxis])

        return total_ll, posterior

    def _m_step(
            self,
            X: np.ndarray,
            posterior: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """M-step: Update class and item probabilities"""
        n_obs, n_items = X.shape
        n_classes = posterior.shape[1]

        # Update class proportions
        class_counts = posterior.sum(axis=0)
        class_probs = class_counts / n_obs

        # Update item probabilities
        item_probs = np.zeros((n_classes, n_items))
        for k in range(n_classes):
            weighted_sum = (posterior[:, k:k+1] * X).sum(axis=0)
            item_probs[k] = weighted_sum / (class_counts[k] + 1e-10)

        # Avoid boundary values
        item_probs = np.clip(item_probs, 0.001, 0.999)

        return class_probs, item_probs

    def _calculate_entropy(self, posterior: np.ndarray) -> float:
        """
        Calculate entropy-based classification quality.

        E = 1 - (sum of -p*log(p)) / (N * log(K))

        Values > 0.8 indicate good classification.
        """
        n_obs, n_classes = posterior.shape

        # Avoid log(0)
        posterior_safe = np.clip(posterior, 1e-10, 1)

        # Individual entropy
        individual_entropy = -np.sum(posterior_safe * np.log(posterior_safe), axis=1)

        # Normalized entropy
        max_entropy = np.log(n_classes)
        entropy = 1 - individual_entropy.sum() / (n_obs * max_entropy)

        return entropy

    def fit_range(
            self,
            X: np.ndarray,
            min_classes: int = 2,
            max_classes: int = 6,
            item_names: Optional[List[str]] = None
    ) -> LCAComparison:
        """
        Fit models with different numbers of classes and compare.
        """
        results = []
        fit_data = []

        for k in range(min_classes, max_classes + 1):
            logger.info(f"Fitting {k}-class model...")
            try:
                result = self.fit(X, k, item_names)
                results.append(result)
                # Smallest class proportion by modal assignment (matches manuscript Table 5)
                modal_counts = np.bincount(result.class_assignments, minlength=k)
                smallest_class = modal_counts.min() / modal_counts.sum()
                fit_data.append({
                    'Classes': k,
                    'LL': result.log_likelihood,
                    'Parameters': result.n_parameters,
                    'AIC': result.aic,
                    'BIC': result.bic,
                    'Entropy': result.entropy,
                    'SmallestClass': smallest_class,
                    'Converged': result.converged
                })
            except Exception as e:
                logger.warning(f"Failed to fit {k}-class model: {e}")

        fit_table = pd.DataFrame(fit_data)

        # Recommend based on BIC (primary) and entropy
        if len(results) > 0:
            # Find lowest BIC with acceptable entropy
            valid_results = [(r, d) for r, d in zip(results, fit_data)
                            if d['Entropy'] > 0.6]

            if valid_results:
                best_idx = np.argmin([d['BIC'] for _, d in valid_results])
                recommended = valid_results[best_idx][0].n_classes
                reason = f"Lowest BIC with entropy > 0.6"
            else:
                best_idx = np.argmin(fit_table['BIC'])
                recommended = fit_table.iloc[best_idx]['Classes']
                reason = "Lowest BIC (entropy < 0.6 for all models)"
        else:
            recommended = min_classes
            reason = "No successful models"

        return LCAComparison(
            results=results,
            fit_table=fit_table,
            recommended_classes=int(recommended),
            recommendation_reason=reason
        )


def run_lca_analysis(df: pd.DataFrame) -> Tuple[LCAComparison, LCAResult]:
    """
    Run LCA on corruption-related indicators.

    Returns:
        Tuple of (comparison across models, best model result)
    """
    # Select indicator columns
    indicators = [
        'corruption_definition_bribery',
        'corruption_definition_abuse_of_power',
        'corruption_definition_nepotism',
        'corruption_definition_extortion',
        'corruption_definition_gift_giving',
        'corruption_justified'
    ]

    # Filter to available columns
    available = [col for col in indicators if col in df.columns]

    if len(available) < 3:
        raise ValueError(f"Need at least 3 indicators, found {len(available)}")

    # Create indicator matrix
    X = df[available].dropna().values.astype(float)

    logger.info(f"Running LCA with {X.shape[0]} observations and {X.shape[1]} indicators")

    # Fit models
    analyzer = LatentClassAnalyzer(n_init=100, random_state=42)
    comparison = analyzer.fit_range(X, min_classes=2, max_classes=5, item_names=available)

    # Get best model
    best_k = comparison.recommended_classes
    best_result = [r for r in comparison.results if r.n_classes == best_k][0]

    return comparison, best_result


def generate_lca_latex_table(result: LCAResult, filename: str = "table_lca_profiles") -> str:
    """Generate LaTeX table for LCA class profiles"""

    profiles = result.class_profiles()
    n_classes = result.n_classes

    # Build table rows
    rows = []
    for item in profiles.index:
        # Clean item name
        clean_name = item.replace('corruption_definition_', '').replace('_', ' ').title()
        row_data = [clean_name]
        for k in range(n_classes):
            prob = profiles.iloc[profiles.index.get_loc(item), k]
            row_data.append(f"{prob:.2f}")
        rows.append(" & ".join(row_data) + r" \\")

    rows_str = "\n".join(rows)

    # Class proportions row
    prop_row = "\\textit{Class proportion}"
    for k in range(n_classes):
        prop_row += f" & {result.class_proportions[k]:.2f}"
    prop_row += r" \\"

    # Column spec
    col_spec = "l" + "c" * n_classes

    # Header
    header_cols = ["\\textbf{Indicator}"]
    for k in range(n_classes):
        header_cols.append(f"\\textbf{{Class {k+1}}}")
    header = " & ".join(header_cols) + r" \\"

    latex = f"""
\\begin{{table}}[htbp]
\\centering
\\caption{{Latent Class Analysis: Item Response Probabilities ({n_classes}-Class Solution)}}
\\label{{tab:lca_profiles}}
\\begin{{tabular}}{{{col_spec}}}
\\hline
{header}
\\hline
{rows_str}
\\hline
{prop_row}
\\hline
\\end{{tabular}}
\\begin{{tablenotes}}
\\small
\\item \\textit{{Note.}} N = {len(result.class_assignments)}. Entropy = {result.entropy:.3f}. BIC = {result.bic:.1f}.
\\end{{tablenotes}}
\\end{{table}}
"""

    return latex


if __name__ == "__main__":
    import sys
    sys.path.insert(0, '.')
    from aisap.src.ingestion.parser import load_survey_data

    logging.basicConfig(level=logging.INFO)

    df, _ = load_survey_data()

    print("\n" + "="*60)
    print("LATENT CLASS ANALYSIS")
    print("="*60)

    comparison, best = run_lca_analysis(df)

    print("\n=== Model Comparison ===")
    print(comparison.fit_table.to_string(index=False))

    print(f"\nRecommended: {comparison.recommended_classes} classes")
    print(f"Reason: {comparison.recommendation_reason}")

    print("\n=== Class Profiles ===")
    print(best.class_profiles().round(3))

    print(f"\n=== Class Sizes ===")
    for k in range(best.n_classes):
        n_in_class = (best.class_assignments == k).sum()
        pct = n_in_class / len(best.class_assignments) * 100
        print(f"Class {k+1}: {n_in_class} ({pct:.1f}%)")

"""
Publication-Quality Visualization Module
Generates figures suitable for LaTeX academic papers
"""

import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

# Set publication-quality defaults
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.8,
    'lines.linewidth': 1.5,
})


class PublicationPlotter:
    """
    Generate publication-ready figures for LaTeX papers.
    """

    # APA color palette
    COLORS = {
        'primary': '#2E86AB',
        'secondary': '#A23B72',
        'tertiary': '#F18F01',
        'quaternary': '#C73E1D',
        'neutral': '#666666',
        'positive': '#2E7D32',
        'negative': '#C62828'
    }

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or Path("outputs/figures")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def prevalence_plot(
            self,
            prevalences: List,  # List of PrevalenceResult
            title: str = "Prevalence of Key Outcomes",
            filename: str = "fig_prevalence"
    ) -> Path:
        """
        Create horizontal bar plot of prevalence estimates with confidence intervals.
        """
        # Extract data
        labels = [p.variable for p in prevalences]
        values = [p.prevalence * 100 for p in prevalences]
        ci_low = [(p.prevalence - p.ci_low) * 100 for p in prevalences]
        ci_high = [(p.ci_high - p.prevalence) * 100 for p in prevalences]
        errors = [ci_low, ci_high]

        # Create figure
        fig, ax = plt.subplots(figsize=(6.5, 4))

        y_pos = np.arange(len(labels))
        bars = ax.barh(y_pos, values, xerr=errors, capsize=3,
                       color=self.COLORS['primary'], alpha=0.8,
                       edgecolor='white', linewidth=0.5)

        # Add value labels
        for i, (v, bar) in enumerate(zip(values, bars)):
            ax.text(v + 2, i, f'{v:.1f}%', va='center', fontsize=9)

        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels)
        ax.set_xlabel('Prevalence (%)')
        ax.set_xlim(0, max(values) + 15)
        ax.set_title(title, fontweight='bold', pad=10)

        # Add reference line at 50%
        ax.axvline(x=50, color='gray', linestyle='--', linewidth=0.8, alpha=0.5)

        plt.tight_layout()

        # Save
        filepath = self.output_dir / f"{filename}.pdf"
        plt.savefig(filepath, format='pdf', bbox_inches='tight')
        plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
        plt.close()

        logger.info(f"Saved prevalence plot to {filepath}")
        return filepath

    def corruption_definition_plot(
            self,
            df: pd.DataFrame,
            filename: str = "fig_corruption_definitions"
    ) -> Path:
        """
        Create bar plot of corruption definition endorsement rates.
        """
        # Extract corruption definition columns
        cols = [c for c in df.columns if c.startswith('corruption_definition_') and
                not c.endswith('_code') and c != 'corruption_definition']

        if not cols:
            logger.warning("No corruption definition columns found")
            return None

        # Calculate endorsement rates
        rates = {}
        labels_map = {
            'corruption_definition_bribery': 'Bribery',
            'corruption_definition_abuse_of_power': 'Abuse of Power',
            'corruption_definition_nepotism': 'Nepotism',
            'corruption_definition_extortion': 'Extortion',
            'corruption_definition_gift_giving': 'Gift Giving'
        }

        for col in cols:
            if col in labels_map:
                rates[labels_map[col]] = df[col].mean() * 100

        if not rates:
            return None

        # Sort by rate
        sorted_items = sorted(rates.items(), key=lambda x: x[1], reverse=True)
        labels = [item[0] for item in sorted_items]
        values = [item[1] for item in sorted_items]

        # Create figure
        fig, ax = plt.subplots(figsize=(6.5, 3.5))

        colors = [self.COLORS['primary'] if v > 50 else self.COLORS['neutral']
                  for v in values]

        bars = ax.barh(range(len(labels)), values, color=colors, alpha=0.85,
                       edgecolor='white', linewidth=0.5)

        # Add value labels
        for i, (v, bar) in enumerate(zip(values, bars)):
            ax.text(v + 1, i, f'{v:.1f}%', va='center', fontsize=9)

        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels)
        ax.set_xlabel('Endorsement Rate (%)')
        ax.set_xlim(0, 100)
        ax.set_title('Actions Considered Corrupt by Students', fontweight='bold', pad=10)

        plt.tight_layout()

        # Save
        filepath = self.output_dir / f"{filename}.pdf"
        plt.savefig(filepath, format='pdf', bbox_inches='tight')
        plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
        plt.close()

        logger.info(f"Saved corruption definition plot to {filepath}")
        return filepath

    def gender_comparison_plot(
            self,
            df: pd.DataFrame,
            outcome_var: str = 'corruption_justified',
            filename: str = "fig_gender_comparison"
    ) -> Path:
        """
        Create grouped bar plot comparing outcomes by gender.
        """
        if 'gender' not in df.columns or outcome_var not in df.columns:
            logger.warning(f"Required columns not found")
            return None

        # Calculate proportions by gender
        gender_map = {0: 'Female', 1: 'Male'}
        outcome_map = {0: 'No', 1: 'Yes'}

        crosstab = pd.crosstab(df['gender'], df[outcome_var], normalize='index') * 100

        # Create figure
        fig, ax = plt.subplots(figsize=(5, 4))

        x = np.arange(len(gender_map))
        width = 0.35

        # Get values for "Yes" response
        yes_col = 1 if 1 in crosstab.columns else crosstab.columns[-1]
        values = [crosstab.loc[g, yes_col] if g in crosstab.index else 0
                  for g in gender_map.keys()]

        bars = ax.bar(x, values, width, color=[self.COLORS['secondary'], self.COLORS['primary']],
                      alpha=0.85, edgecolor='white', linewidth=0.5)

        # Add value labels
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                    f'{val:.1f}%', ha='center', va='bottom', fontsize=10)

        ax.set_ylabel('Percentage (%)')
        ax.set_xticks(x)
        ax.set_xticklabels(list(gender_map.values()))
        ax.set_ylim(0, max(values) + 15)

        outcome_label = outcome_var.replace('_', ' ').title()
        ax.set_title(f'{outcome_label} by Gender', fontweight='bold', pad=10)

        plt.tight_layout()

        # Save
        filepath = self.output_dir / f"{filename}.pdf"
        plt.savefig(filepath, format='pdf', bbox_inches='tight')
        plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
        plt.close()

        logger.info(f"Saved gender comparison plot to {filepath}")
        return filepath

    def age_distribution_plot(
            self,
            df: pd.DataFrame,
            filename: str = "fig_age_distribution"
    ) -> Path:
        """
        Create histogram of age distribution.
        """
        if 'age' not in df.columns:
            return None

        fig, ax = plt.subplots(figsize=(5, 3.5))

        ages = df['age'].dropna()

        ax.hist(ages, bins=20, color=self.COLORS['primary'], alpha=0.7,
                edgecolor='white', linewidth=0.5)

        # Add mean line
        mean_age = ages.mean()
        ax.axvline(x=mean_age, color=self.COLORS['secondary'], linestyle='--',
                   linewidth=1.5, label=f'Mean = {mean_age:.1f}')

        ax.set_xlabel('Age (years)')
        ax.set_ylabel('Frequency')
        ax.set_title('Age Distribution of Respondents', fontweight='bold', pad=10)
        ax.legend()

        plt.tight_layout()

        filepath = self.output_dir / f"{filename}.pdf"
        plt.savefig(filepath, format='pdf', bbox_inches='tight')
        plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
        plt.close()

        logger.info(f"Saved age distribution plot to {filepath}")
        return filepath


def generate_all_figures(df: pd.DataFrame, prevalences: List, output_dir: Optional[Path] = None) -> Dict[str, Path]:
    """
    Generate all publication figures.
    """
    plotter = PublicationPlotter(output_dir)
    figures = {}

    # Prevalence plot
    if prevalences:
        fig_path = plotter.prevalence_plot(prevalences)
        if fig_path:
            figures['prevalence'] = fig_path

    # Corruption definitions
    fig_path = plotter.corruption_definition_plot(df)
    if fig_path:
        figures['corruption_definitions'] = fig_path

    # Gender comparison
    fig_path = plotter.gender_comparison_plot(df)
    if fig_path:
        figures['gender_comparison'] = fig_path

    # Age distribution
    fig_path = plotter.age_distribution_plot(df)
    if fig_path:
        figures['age_distribution'] = fig_path

    return figures


if __name__ == "__main__":
    from aisap.src.ingestion.parser import load_survey_data
    from aisap.src.analysis.descriptive import run_descriptive_analysis

    df, _ = load_survey_data()
    results = run_descriptive_analysis(df)

    figures = generate_all_figures(df, results.prevalence_estimates)
    print(f"\nGenerated {len(figures)} figures:")
    for name, path in figures.items():
        print(f"  {name}: {path}")

"""
Advanced Visualization Module
LCA profiles, network graphs, and other advanced plots
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

# Publication settings
plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'axes.spines.top': False,
    'axes.spines.right': False,
})


def plot_lca_profiles(
        result,  # LCAResult
        output_dir: Optional[Path] = None,
        filename: str = "fig_lca_profiles"
) -> Path:
    """
    Create LCA profile plot showing item probabilities by class.
    """
    output_dir = output_dir or Path("aisap/outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    profiles = result.class_profiles()
    n_classes = result.n_classes
    n_items = len(profiles)

    # Clean item names
    clean_names = []
    for name in profiles.index:
        clean = name.replace('corruption_definition_', '').replace('_', ' ').title()
        if clean == 'Corruption Justified':
            clean = 'Justifies Corruption'
        clean_names.append(clean)

    # Create figure
    fig, ax = plt.subplots(figsize=(8, 5))

    x = np.arange(n_items)
    width = 0.35

    # Color palette
    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

    # Plot bars for each class
    for k in range(n_classes):
        offset = (k - n_classes/2 + 0.5) * width
        values = profiles.iloc[:, k].values
        bars = ax.bar(x + offset, values, width, label=f'Class {k+1} (n={int(result.class_proportions[k]*len(result.class_assignments))})',
                     color=colors[k], alpha=0.85, edgecolor='white')

        # Add value labels on bars
        for bar, val in zip(bars, values):
            if val > 0.1:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                       f'{val:.0%}', ha='center', va='bottom', fontsize=8)

    ax.set_ylabel('Probability of Endorsement')
    ax.set_xticks(x)
    ax.set_xticklabels(clean_names, rotation=45, ha='right')
    ax.set_ylim(0, 1.15)
    ax.legend(loc='upper right', frameon=True)
    ax.set_title('Latent Class Profiles: Corruption Attitudes', fontweight='bold', pad=15)

    # Add class interpretation annotations
    ax.annotate('Narrow Definition\nHigher Justification', xy=(0.15, 0.95), xycoords='axes fraction',
                fontsize=9, style='italic', color=colors[0])
    ax.annotate('Broad Definition\nLower Justification', xy=(0.55, 0.95), xycoords='axes fraction',
                fontsize=9, style='italic', color=colors[1])

    plt.tight_layout()

    # Save
    filepath = output_dir / f"{filename}.pdf"
    plt.savefig(filepath, format='pdf', bbox_inches='tight')
    plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
    plt.close()

    logger.info(f"Saved LCA profile plot to {filepath}")
    return filepath


def plot_lca_model_selection(
        comparison,  # LCAComparison
        output_dir: Optional[Path] = None,
        filename: str = "fig_lca_model_selection"
) -> Path:
    """
    Create elbow plot for LCA model selection (BIC by number of classes).
    """
    output_dir = output_dir or Path("aisap/outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    fit_table = comparison.fit_table

    fig, ax1 = plt.subplots(figsize=(6, 4))

    # BIC line
    ax1.plot(fit_table['Classes'], fit_table['BIC'], 'o-', color='#2E86AB',
             linewidth=2, markersize=8, label='BIC')
    ax1.set_xlabel('Number of Classes')
    ax1.set_ylabel('BIC', color='#2E86AB')
    ax1.tick_params(axis='y', labelcolor='#2E86AB')

    # Mark recommended
    rec_k = comparison.recommended_classes
    rec_bic = fit_table[fit_table['Classes'] == rec_k]['BIC'].values[0]
    ax1.scatter([rec_k], [rec_bic], color='#C73E1D', s=200, zorder=5,
                marker='*', label=f'Recommended ({rec_k} classes)')

    # Entropy line on secondary axis
    ax2 = ax1.twinx()
    ax2.plot(fit_table['Classes'], fit_table['Entropy'], 's--', color='#A23B72',
             linewidth=1.5, markersize=6, alpha=0.7, label='Entropy')
    ax2.set_ylabel('Entropy', color='#A23B72')
    ax2.tick_params(axis='y', labelcolor='#A23B72')
    ax2.axhline(y=0.8, color='#A23B72', linestyle=':', alpha=0.5)

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')

    ax1.set_title('LCA Model Selection', fontweight='bold')
    ax1.set_xticks(fit_table['Classes'])

    plt.tight_layout()

    filepath = output_dir / f"{filename}.pdf"
    plt.savefig(filepath, format='pdf', bbox_inches='tight')
    plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
    plt.close()

    logger.info(f"Saved LCA model selection plot to {filepath}")
    return filepath


def plot_class_comparison_by_demographics(
        df: pd.DataFrame,
        class_assignments: np.ndarray,
        output_dir: Optional[Path] = None,
        filename: str = "fig_lca_demographics"
) -> Path:
    """
    Compare latent classes by demographic characteristics.
    """
    output_dir = output_dir or Path("aisap/outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Add class assignment to dataframe
    df_with_class = df.iloc[:len(class_assignments)].copy()
    df_with_class['latent_class'] = class_assignments + 1  # 1-indexed

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    colors = ['#2E86AB', '#A23B72']

    # Gender by class
    ax1 = axes[0]
    gender_by_class = pd.crosstab(df_with_class['latent_class'],
                                   df_with_class['gender'], normalize='index') * 100

    x = np.arange(2)
    width = 0.35

    if 0 in gender_by_class.columns and 1 in gender_by_class.columns:
        bars1 = ax1.bar(x - width/2, gender_by_class[0], width, label='Female', color='#E91E63', alpha=0.8)
        bars2 = ax1.bar(x + width/2, gender_by_class[1], width, label='Male', color='#2196F3', alpha=0.8)

        ax1.set_ylabel('Percentage (%)')
        ax1.set_xlabel('Latent Class')
        ax1.set_xticks(x)
        ax1.set_xticklabels(['Class 1\n(Narrow Def.)', 'Class 2\n(Broad Def.)'])
        ax1.legend()
        ax1.set_title('Gender Distribution by Class', fontweight='bold')

    # Age by class
    ax2 = axes[1]
    class1_ages = df_with_class[df_with_class['latent_class'] == 1]['age'].dropna()
    class2_ages = df_with_class[df_with_class['latent_class'] == 2]['age'].dropna()

    bp = ax2.boxplot([class1_ages, class2_ages], patch_artist=True,
                      labels=['Class 1\n(Narrow Def.)', 'Class 2\n(Broad Def.)'])

    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax2.set_ylabel('Age (years)')
    ax2.set_title('Age Distribution by Class', fontweight='bold')

    # Add mean annotations
    for i, ages in enumerate([class1_ages, class2_ages], 1):
        ax2.annotate(f'M={ages.mean():.1f}', xy=(i, ages.max() + 1),
                    ha='center', fontsize=9)

    plt.tight_layout()

    filepath = output_dir / f"{filename}.pdf"
    plt.savefig(filepath, format='pdf', bbox_inches='tight')
    plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
    plt.close()

    logger.info(f"Saved LCA demographics plot to {filepath}")
    return filepath


def plot_network_graph(
        result,  # NetworkResult
        output_dir: Optional[Path] = None,
        filename: str = "fig_network"
) -> Path:
    """
    Create network visualization of corruption attitude relationships.
    """
    output_dir = output_dir or Path("aisap/outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        import networkx as nx
    except ImportError:
        logger.error("networkx required for network visualization")
        raise

    # Create graph from adjacency matrix
    adj = result.adjacency_matrix
    node_names = result.node_names
    n = len(node_names)

    # Create weighted graph
    G = nx.Graph()
    for i, name in enumerate(node_names):
        G.add_node(name)

    for i in range(n):
        for j in range(i + 1, n):
            weight = adj[i, j]
            if abs(weight) > 0.05:  # Threshold for display
                G.add_edge(node_names[i], node_names[j], weight=abs(weight),
                          color='#2E86AB' if weight > 0 else '#C73E1D')

    fig, ax = plt.subplots(figsize=(10, 8))

    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

    # Node sizes based on strength centrality
    centrality = result.centrality_metrics
    node_sizes = [300 + 500 * centrality.loc[n, 'strength'] / centrality['strength'].max()
                  for n in node_names]

    # Edge colors and widths
    edge_colors = [G[u][v].get('color', '#2E86AB') for u, v in G.edges()]
    edge_widths = [1 + 3 * G[u][v]['weight'] for u, v in G.edges()]

    # Draw network
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color='#F5F5F5',
                          edgecolors='#333333', linewidths=2, ax=ax)
    nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.7,
                          edge_color=edge_colors, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=9, font_weight='bold', ax=ax)

    # Add edge weight labels for strong connections
    edge_labels = {(u, v): f"{G[u][v]['weight']:.2f}"
                   for u, v in G.edges() if G[u][v]['weight'] > 0.3}
    nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8, ax=ax)

    ax.set_title('Corruption Attitude Network\n(Node size = centrality, edge width = correlation strength)',
                fontweight='bold', fontsize=12)
    ax.axis('off')

    plt.tight_layout()

    filepath = output_dir / f"{filename}.pdf"
    plt.savefig(filepath, format='pdf', bbox_inches='tight')
    plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
    plt.close()

    logger.info(f"Saved network plot to {filepath}")
    return filepath


def plot_centrality_comparison(
        result,  # NetworkResult
        output_dir: Optional[Path] = None,
        filename: str = "fig_centrality"
) -> Path:
    """
    Create bar plot comparing node centrality metrics.
    """
    output_dir = output_dir or Path("aisap/outputs/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    centrality = result.centrality_metrics
    nodes = centrality.index.tolist()

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#1B998B', '#7B2D26']

    # Strength centrality
    ax1 = axes[0]
    sorted_strength = centrality['strength'].sort_values(ascending=True)
    bars = ax1.barh(range(len(sorted_strength)), sorted_strength.values,
                   color=[colors[i % len(colors)] for i in range(len(sorted_strength))])
    ax1.set_yticks(range(len(sorted_strength)))
    ax1.set_yticklabels(sorted_strength.index)
    ax1.set_xlabel('Strength Centrality')
    ax1.set_title('Strength Centrality\n(Sum of connection weights)', fontweight='bold')

    # Add value labels
    for i, (idx, val) in enumerate(sorted_strength.items()):
        ax1.text(val + 0.02, i, f'{val:.2f}', va='center', fontsize=9)

    # Expected Influence
    ax2 = axes[1]
    sorted_ei = centrality['expected_influence'].sort_values(ascending=True)
    bars = ax2.barh(range(len(sorted_ei)), sorted_ei.values,
                   color=[colors[i % len(colors)] for i in range(len(sorted_ei))])
    ax2.set_yticks(range(len(sorted_ei)))
    ax2.set_yticklabels(sorted_ei.index)
    ax2.set_xlabel('Expected Influence')
    ax2.set_title('Expected Influence\n(Sum of signed weights)', fontweight='bold')

    # Add value labels
    for i, (idx, val) in enumerate(sorted_ei.items()):
        ax2.text(val + 0.02 if val >= 0 else val - 0.15, i, f'{val:.2f}', va='center', fontsize=9)

    plt.tight_layout()

    filepath = output_dir / f"{filename}.pdf"
    plt.savefig(filepath, format='pdf', bbox_inches='tight')
    plt.savefig(filepath.with_suffix('.png'), format='png', bbox_inches='tight')
    plt.close()

    logger.info(f"Saved centrality plot to {filepath}")
    return filepath


if __name__ == "__main__":
    import sys
    sys.path.insert(0, '.')
    from aisap.src.ingestion.parser import load_survey_data
    from aisap.src.analysis.latent_class import run_lca_analysis
    from aisap.src.analysis.network import run_network_analysis

    logging.basicConfig(level=logging.INFO)

    df, _ = load_survey_data()

    # LCA plots
    comparison, best = run_lca_analysis(df)
    plot_lca_profiles(best)
    plot_lca_model_selection(comparison)
    plot_class_comparison_by_demographics(df, best.class_assignments)

    # Network plots
    network_result = run_network_analysis(df)
    plot_network_graph(network_result)
    plot_centrality_comparison(network_result)

    print("All advanced plots generated!")

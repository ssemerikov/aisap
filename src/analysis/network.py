"""
Network Psychometrics Module
Corruption belief network analysis using partial correlations
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import logging
import warnings

logger = logging.getLogger(__name__)

# Optional imports for network analysis
try:
    import networkx as nx
    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False
    logger.warning("networkx not installed, basic network analysis unavailable")


@dataclass
class NetworkResult:
    """Results from network analysis"""
    adjacency_matrix: np.ndarray
    node_names: List[str]
    centrality_metrics: pd.DataFrame
    edge_list: pd.DataFrame
    density: float
    n_edges: int
    n_nodes: int
    communities: Optional[Dict[str, int]] = None

    def get_central_nodes(self, metric: str = 'strength', top_n: int = 3) -> List[str]:
        """Get most central nodes by specified metric"""
        sorted_df = self.centrality_metrics.sort_values(metric, ascending=False)
        return sorted_df.head(top_n).index.tolist()

    def get_strongest_edges(self, top_n: int = 5) -> pd.DataFrame:
        """Get strongest edges by weight"""
        return self.edge_list.nlargest(top_n, 'weight')


class CorruptionNetworkAnalyzer:
    """
    Network analysis of corruption attitudes using partial correlations.

    Implements co-occurrence network and regularized partial correlation
    network to identify central beliefs and belief clusters.
    """

    def __init__(self, method: str = 'correlation', threshold: float = 0.1):
        """
        Parameters:
        -----------
        method : str
            'correlation' for Pearson correlations
            'partial' for partial correlations (requires more data)
        threshold : float
            Minimum absolute edge weight to include
        """
        self.method = method
        self.threshold = threshold

    def fit(self, X: np.ndarray, node_names: Optional[List[str]] = None) -> NetworkResult:
        """
        Fit network model to binary indicator data.

        Parameters:
        -----------
        X : np.ndarray
            Binary indicator matrix (n_obs, n_items)
        node_names : List[str], optional
            Names for each node (item)

        Returns:
        --------
        NetworkResult
        """
        n_obs, n_items = X.shape

        if node_names is None:
            node_names = [f'Item_{i}' for i in range(n_items)]

        # Calculate adjacency matrix
        if self.method == 'correlation':
            adj_matrix = self._correlation_network(X)
        elif self.method == 'partial':
            adj_matrix = self._partial_correlation_network(X)
        else:
            raise ValueError(f"Unknown method: {self.method}")

        # Apply threshold
        adj_matrix_thresholded = adj_matrix.copy()
        adj_matrix_thresholded[np.abs(adj_matrix_thresholded) < self.threshold] = 0
        np.fill_diagonal(adj_matrix_thresholded, 0)

        # Build edge list
        edge_list = self._build_edge_list(adj_matrix_thresholded, node_names)

        # Calculate centrality metrics
        centrality = self._calculate_centrality(adj_matrix_thresholded, node_names)

        # Network statistics
        n_edges = (np.abs(adj_matrix_thresholded) > 0).sum() // 2
        max_edges = n_items * (n_items - 1) // 2
        density = n_edges / max_edges if max_edges > 0 else 0

        # Community detection
        communities = self._detect_communities(adj_matrix_thresholded, node_names)

        return NetworkResult(
            adjacency_matrix=adj_matrix_thresholded,
            node_names=node_names,
            centrality_metrics=centrality,
            edge_list=edge_list,
            density=density,
            n_edges=n_edges,
            n_nodes=n_items,
            communities=communities
        )

    def _correlation_network(self, X: np.ndarray) -> np.ndarray:
        """Calculate correlation-based adjacency matrix"""
        # Use tetrachoric correlation approximation for binary data
        # For simplicity, using Pearson (adequate for this application)
        corr_matrix = np.corrcoef(X.T)
        return corr_matrix

    def _partial_correlation_network(self, X: np.ndarray) -> np.ndarray:
        """Calculate partial correlation matrix"""
        # Regularized precision matrix approach
        corr_matrix = np.corrcoef(X.T)

        # Add small regularization for numerical stability
        n = corr_matrix.shape[0]
        corr_reg = corr_matrix + 0.01 * np.eye(n)

        try:
            # Precision matrix (inverse correlation)
            precision = np.linalg.inv(corr_reg)

            # Convert to partial correlations
            diag = np.sqrt(np.diag(precision))
            partial_corr = -precision / np.outer(diag, diag)
            np.fill_diagonal(partial_corr, 1)

            return partial_corr
        except np.linalg.LinAlgError:
            logger.warning("Singular matrix in partial correlation, falling back to correlation")
            return corr_matrix

    def _build_edge_list(self, adj_matrix: np.ndarray, node_names: List[str]) -> pd.DataFrame:
        """Build edge list from adjacency matrix"""
        edges = []
        n = adj_matrix.shape[0]

        for i in range(n):
            for j in range(i + 1, n):
                weight = adj_matrix[i, j]
                if weight != 0:
                    edges.append({
                        'source': node_names[i],
                        'target': node_names[j],
                        'weight': abs(weight),
                        'sign': 'positive' if weight > 0 else 'negative'
                    })

        return pd.DataFrame(edges).sort_values('weight', ascending=False).reset_index(drop=True)

    def _calculate_centrality(self, adj_matrix: np.ndarray, node_names: List[str]) -> pd.DataFrame:
        """Calculate centrality metrics for each node"""
        n = adj_matrix.shape[0]

        # Strength centrality (sum of absolute edge weights)
        strength = np.abs(adj_matrix).sum(axis=1)

        # Degree centrality (number of connections)
        degree = (np.abs(adj_matrix) > 0).sum(axis=1) - 1  # Exclude self

        # Expected influence (sum of signed edge weights)
        expected_influence = adj_matrix.sum(axis=1)

        # Closeness centrality (if networkx available)
        if HAS_NETWORKX:
            G = nx.from_numpy_array(np.abs(adj_matrix))
            closeness = list(nx.closeness_centrality(G).values())
            betweenness = list(nx.betweenness_centrality(G).values())
        else:
            closeness = [np.nan] * n
            betweenness = [np.nan] * n

        centrality_df = pd.DataFrame({
            'strength': strength,
            'degree': degree,
            'expected_influence': expected_influence,
            'closeness': closeness,
            'betweenness': betweenness
        }, index=node_names)

        return centrality_df

    def _detect_communities(self, adj_matrix: np.ndarray, node_names: List[str]) -> Optional[Dict[str, int]]:
        """Detect communities using simple clustering"""
        if not HAS_NETWORKX:
            return None

        try:
            # Create weighted graph
            G = nx.from_numpy_array(np.abs(adj_matrix))

            # Use greedy modularity
            from networkx.algorithms.community import greedy_modularity_communities
            communities = list(greedy_modularity_communities(G))

            # Map nodes to community IDs
            community_map = {}
            for comm_id, comm in enumerate(communities):
                for node_idx in comm:
                    community_map[node_names[node_idx]] = comm_id

            return community_map
        except Exception as e:
            logger.warning(f"Community detection failed: {e}")
            return None


def run_network_analysis(df: pd.DataFrame) -> NetworkResult:
    """
    Run network analysis on corruption-related indicators.

    Returns:
        NetworkResult with centrality metrics and edge weights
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

    # Clean names for display
    clean_names = [
        'Bribery',
        'Abuse of Power',
        'Nepotism',
        'Extortion',
        'Gift Giving',
        'Justifies Corruption'
    ]

    # Filter to available columns
    available = [col for col in indicators if col in df.columns]
    clean_available = [clean_names[i] for i, col in enumerate(indicators) if col in df.columns]

    if len(available) < 3:
        raise ValueError(f"Need at least 3 indicators, found {len(available)}")

    # Create indicator matrix
    X = df[available].dropna().values.astype(float)

    logger.info(f"Running network analysis with {X.shape[0]} observations and {X.shape[1]} indicators")

    # Fit network
    analyzer = CorruptionNetworkAnalyzer(method='correlation', threshold=0.05)
    result = analyzer.fit(X, node_names=clean_available)

    return result


def generate_network_latex_table(result: NetworkResult, filename: str = "table_network_centrality") -> str:
    """Generate LaTeX table for network centrality metrics"""

    centrality = result.centrality_metrics

    # Build rows
    rows = []
    for node in centrality.index:
        row_data = [
            node,
            f"{centrality.loc[node, 'strength']:.2f}",
            f"{int(centrality.loc[node, 'degree'])}",
            f"{centrality.loc[node, 'expected_influence']:.2f}",
        ]
        if not np.isnan(centrality.loc[node, 'betweenness']):
            row_data.append(f"{centrality.loc[node, 'betweenness']:.3f}")
        else:
            row_data.append("--")
        rows.append(" & ".join(row_data) + r" \\")

    rows_str = "\n".join(rows)

    latex = f"""
\\begin{{table}}[htbp]
\\centering
\\caption{{Network Centrality Metrics for Corruption Attitudes}}
\\label{{tab:network_centrality}}
\\begin{{tabular}}{{lcccc}}
\\hline
\\textbf{{Node}} & \\textbf{{Strength}} & \\textbf{{Degree}} & \\textbf{{EI}} & \\textbf{{Betweenness}} \\\\
\\hline
{rows_str}
\\hline
\\end{{tabular}}
\\begin{{tablenotes}}
\\small
\\item \\textit{{Note.}} EI = Expected Influence. Network density = {result.density:.3f}. N edges = {result.n_edges}.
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
    print("NETWORK ANALYSIS")
    print("="*60)

    result = run_network_analysis(df)

    print("\n=== Centrality Metrics ===")
    print(result.centrality_metrics.round(3))

    print("\n=== Strongest Edges ===")
    print(result.get_strongest_edges(10))

    print(f"\n=== Network Statistics ===")
    print(f"Nodes: {result.n_nodes}")
    print(f"Edges: {result.n_edges}")
    print(f"Density: {result.density:.3f}")

    if result.communities:
        print("\n=== Communities ===")
        for node, comm in result.communities.items():
            print(f"  {node}: Community {comm}")

    print("\n=== Most Central Nodes ===")
    print(f"By strength: {result.get_central_nodes('strength')}")

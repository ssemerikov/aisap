# Supplementary Materials & Reproducible Pipeline

This directory accompanies the manuscript *“Defining corruption, tolerating corruption:
heterogeneity in student attitudes toward corruption in Ukrainian higher education during
wartime.”* It contains the anonymized data, the survey instrument, a codebook, and
instructions to reproduce every reported statistic and figure.

## Contents of `supplementary/`

| File | Description |
|---|---|
| `anonymized_dataset.csv` | Analysis-ready data, N = 479, 56 columns, UTF-8. The identifying `timestamp` and the raw Ukrainian free-text multiple-response columns are removed; their binary indicator, `_code`, and `_english` columns are retained. |
| `codebook.md` | Variable-by-variable documentation of the CSV: English name, type, question wording, and response coding. |
| `questionnaire_EN_UK.md` | The full survey instrument — Ukrainian original questions, English translations, and response options (columns 1–20). |
| `README.md` | This file. |

## Software environment

- **Python 3** (tested with 3.10). Packages: `pandas`, `numpy`, `scipy`, `statsmodels`,
  `pyyaml`, `openpyxl`, `matplotlib` (see `aisap/requirements.txt`).
- **R** (for the network psychometrics). Packages installed under `~/R/lib`:
  **`qgraph`**, **`bootnet`**, **`psych`** (plus `jsonlite`). The script prepends
  `~/R/lib` to `.libPaths()`, so no global install is required.

## Reproducing the analysis (run from the repository root)

The three entry points must be run in this order, because later steps consume the
outputs of earlier ones.

### 1. Statistics and analysis-ready exports
```bash
python -m aisap.run_revision_analysis
```
Loads and encodes the raw survey (`data/2025_Урегулювання конфліктних ситуацій.xlsx`)
via `aisap/config/variable_codebook.yaml`, then computes descriptives, Wilson
prevalence CIs, bivariate tests (χ²/Cramér’s V, Welch’s t/Cohen’s d), the latent class
analysis (100 random starts, seed 42), the definitional-breadth variable, the ordinal
robustness check, and class-level demographics. Produces:
- `aisap/outputs/reports/numbers_manifest.json` — **every statistic reported in the
  manuscript**, keyed by section (`sample`, `prevalence`, `definitions`, `breadth`,
  `bivariate`, `lca_fit`, `lca_classes`, `lca_profiles`, `class_demographics`,
  `robustness_anticorruption`).
- `aisap/outputs/network_input.csv` — the 6 binary items fed to the R network step.

### 2. Manuscript figures (Python)
```bash
python -m aisap.make_figures
```
Regenerates the matplotlib figures directly from `numbers_manifest.json`, so figures
match the reported numbers exactly:
- `aisap/outputs/figures/fig_corruption_definitions.pdf`
- `aisap/outputs/figures/fig_lca_model_selection.pdf`
- `aisap/outputs/figures/fig_lca_profiles.pdf`

### 3. Belief-network psychometrics (R)
```bash
Rscript aisap/src/analysis/network.R
```
Estimates a tetrachoric + EBICglasso regularized partial-correlation network (EBIC
γ = 0.5, seed 42), node strength / expected influence / betweenness, a case-dropping
bootstrap CS-coefficient, and nonparametric bootstrap edge CIs. Produces:
- `aisap/outputs/network_results.json` — **all network statistics reported in the
  manuscript** (`centrality`, `edges`, `density`, `cs_coefficient`,
  `edge_ci_exclude_zero`, `strongest_negative_edge`, `ebic_tuning_gamma`, …).
- `aisap/outputs/figures/fig_network.pdf`, `aisap/outputs/figures/fig_centrality.pdf`.

(The bootstrap size defaults to `NBOOT=1000`; override via the `NBOOT` environment
variable for a faster smoke test.)

### Regenerating this supplementary dataset
```bash
python -m aisap.export_supplementary
```
Re-exports `supplementary/anonymized_dataset.csv` from the parsed dataframe and adds the
derived `corruption_definition_breadth` column.

## Where the reported numbers live

Every quantitative claim in the manuscript can be traced to one of two machine-readable
files:
- `aisap/outputs/reports/numbers_manifest.json` — descriptive, bivariate, LCA, breadth,
  and robustness statistics.
- `aisap/outputs/network_results.json` — network centrality, edges, density, and
  bootstrap stability statistics.

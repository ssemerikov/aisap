# AISAP Development Documentation

## Academic Integrity Survey Analytics Platform

**Version:** 2.0.0
**Date:** December 2025
**Author:** Claude Code AI Assistant
**Updated:** December 2025 - Added Advanced Analyses (LCA, Network)

---

## 1. Project Overview

### 1.1 Purpose
The Academic Integrity Survey Analytics Platform (AISAP) was developed to analyze survey data on discrimination, sexual harassment, and corruption in Ukrainian higher education institutions. The platform automates statistical analysis and produces publication-ready outputs for top-tier academic journals.

### 1.2 Research Context
- **Survey instrument:** "Урегулювання конфліктних ситуацій" (Conflict Resolution Survey)
- **Data collection:** February 2025
- **Target population:** Ukrainian university students
- **Sample size:** N = 479 valid responses

---

## 2. Development Process

### 2.1 Requirements Analysis
The development began with analysis of the `prompt.txt` specification document, which outlined:
- Target analytical capabilities (descriptive, bivariate, multivariate analysis)
- Ukrainian-English translation requirements
- Publication-quality output standards (APA 7th edition)
- Target journals (Higher Education, Studies in Higher Education, Journal of Business Ethics)

### 2.2 Data Discovery
Initial assumption from specification: n ≈ 70 responses

**Actual data profile discovered:**
- 798 total rows in Excel file
- 319 empty rows (no timestamp)
- **479 valid responses** - significantly larger than expected

This discovery changed the statistical approach:
- Standard asymptotic methods became appropriate
- Bayesian alternatives no longer required as primary approach
- Sample size adequate for Latent Class Analysis

### 2.3 Implementation Phases

#### Phase 1: Infrastructure Setup
- Created modular project structure (`aisap/`)
- Established configuration system with Pydantic validation
- Developed comprehensive variable codebook in YAML format

#### Phase 2: Data Ingestion
- Built Ukrainian survey parser with automatic encoding detection
- Implemented Ukrainian → English translation via codebook mappings
- Created multiple response field expansion (comma-delimited → binary indicators)

#### Phase 3: Statistical Analysis
- Descriptive statistics with Wilson score confidence intervals
- Bivariate tests (chi-square, Fisher's exact, Welch's t-test)
- Effect size calculations (Cramér's V, Cohen's d)

#### Phase 4: Output Generation
- Publication-quality figures (PDF, PNG)
- LaTeX tables for academic manuscripts
- Automated summary reports

---

## 3. Architecture

### 3.1 Module Structure

```
aisap/
├── config/
│   ├── __init__.py
│   ├── settings.py              # Pydantic configuration
│   └── variable_codebook.yaml   # Complete variable definitions
├── src/
│   ├── ingestion/
│   │   ├── __init__.py
│   │   └── parser.py            # UkrainianSurveyParser class
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── descriptive.py       # DescriptiveAnalyzer class
│   │   ├── bivariate.py         # BivariateAnalyzer class
│   │   ├── latent_class.py      # LatentClassAnalyzer (NEW)
│   │   └── network.py           # CorruptionNetworkAnalyzer (NEW)
│   ├── visualization/
│   │   ├── __init__.py
│   │   ├── plots.py             # PublicationPlotter class
│   │   └── advanced_plots.py    # LCA and Network plots (NEW)
│   └── reporting/
│       ├── __init__.py
│       └── latex_tables.py      # LaTeXTableGenerator class
├── outputs/
│   ├── figures/                 # 9 PDF/PNG figures
│   ├── tables/                  # 6 LaTeX tables
│   └── reports/
└── pipeline.py                  # AnalysisPipeline orchestrator
```

### 3.2 Data Flow

```
Excel File (Ukrainian)
        ↓
    parser.py
    (Encoding detection, Translation, Validation)
        ↓
    pandas DataFrame (English variables)
        ↓
    ┌─────────────┬─────────────┬─────────────┐
    ↓             ↓             ↓             ↓
descriptive.py bivariate.py  plots.py    latex_tables.py
    ↓             ↓             ↓             ↓
 Statistics    Test Results   PDF/PNG      .tex files
```

---

## 4. Key Technical Decisions

### 4.1 Statistical Methods

| Decision | Rationale |
|----------|-----------|
| Wilson score CI | Appropriate for rare events (harassment: 1.7%) |
| Welch's t-test | Does not assume equal variance |
| Fisher's exact test | Used for sparse contingency tables |
| Effect sizes always | Required for publication standards |

### 4.2 Ukrainian Language Handling

- All survey responses stored in Ukrainian in raw data
- Translation performed via YAML codebook at parse time
- Binary responses: "Так" → 1, "Ні" → 0
- Multiple response fields split on comma delimiter

### 4.3 Output Standards

- Figures: 300 DPI, serif fonts, APA color palette
- Tables: LaTeX format for direct inclusion in manuscripts
- All statistics include effect sizes and confidence intervals

---

## 5. Research Output

### 5.1 Sample Characteristics

| Characteristic | Value |
|----------------|-------|
| Total N | 479 |
| Gender (Male) | 312 (65.1%) |
| Gender (Female) | 167 (34.9%) |
| Age Mean (SD) | 21.4 (6.3) |
| Age Range | 17-55 |

### 5.2 Key Prevalence Estimates

| Variable | n | % | 95% CI |
|----------|---|---|--------|
| Discrimination experienced | 35 | 7.3 | [5.3, 10.0] |
| Sexual harassment | 8 | 1.7 | [0.8, 3.3] |
| Corruption sometimes justified | 192 | 40.1 | [35.8, 44.5] |

### 5.3 Corruption Definition Endorsement

| Action | n | % |
|--------|---|---|
| Bribery | 386 | 80.6 |
| Abuse of power | 358 | 74.7 |
| Nepotism/favoritism | 294 | 61.4 |
| Extortion | 268 | 55.9 |
| Gift giving | 66 | 13.8 |

### 5.4 Bivariate Associations

| Association | Statistic | p-value | Effect Size |
|-------------|-----------|---------|-------------|
| Gender × Corruption justified | χ²(1) = 1.13 | .287 | V = 0.049 |
| Gender × Discrimination | χ²(1) = 3.81 | .051 | V = 0.089 |
| Age × Corruption justified | t(476.3) = -1.15 | .250 | d = -0.108 |
| Age × Discrimination | t(38.9) = -0.40 | .693 | d = -0.076 |

### 5.5 Latent Class Analysis (NEW)

A 2-class solution was identified based on corruption attitude indicators:

| Metric | Value |
|--------|-------|
| BIC | 3240.9 |
| Entropy | 0.711 |
| Class 1 proportion | 63.3% |
| Class 2 proportion | 36.7% |

**Class Profiles:**

| Indicator | Class 1 ("Narrow Definers") | Class 2 ("Broad Definers") |
|-----------|---------------------------|---------------------------|
| Bribery | 70% | 100% |
| Abuse of power | 61% | 98% |
| Nepotism | 40% | 100% |
| Extortion | 38% | 88% |
| Gift giving | 6% | 27% |
| **Corruption justified** | **48%** | **26%** |

**Key Finding:** Students with narrower corruption definitions are MORE likely to justify corruption (48% vs 26%).

### 5.6 Network Analysis (NEW)

Network analysis of corruption attitude relationships revealed:

| Node | Strength | Degree | Expected Influence |
|------|----------|--------|-------------------|
| Nepotism | 1.00 | 4 | 0.70 |
| Extortion | 0.84 | 4 | 0.71 |
| Bribery | 0.79 | 3 | 0.19 |
| Justifies Corruption | 0.64 | 4 | -0.64 |

**Network Statistics:**
- Density: 0.867 (highly connected)
- N edges: 13

**Key Findings:**
- **Nepotism** is the most central node (highest connectivity)
- **Bribery → Corruption Justified** shows strongest negative edge (r = -0.30)
- Those who recognize bribery as corruption are LESS likely to justify it
- Dense network indicates corruption attitudes form coherent belief system

### 5.7 Key Findings Summary

1. **Low prevalence of harassment and discrimination**
   - Sexual harassment: Only 1.7% (8 cases) - rare event requiring exact tests
   - Discrimination: 7.3% - low but analyzable

2. **Substantial corruption attitude variability**
   - 40% view corruption as sometimes justified
   - No significant gender difference (p = .287)

3. **Clear corruption definition hierarchy**
   - Bribery universally recognized (81%)
   - Gift giving rarely considered corrupt (14%)

4. **Marginally significant gender effect on discrimination**
   - p = .051 for gender × discrimination association
   - Warrants further investigation

5. **Two distinct student typologies identified (LCA)**
   - "Narrow Definers" (63%): More permissive of corruption
   - "Broad Definers" (37%): More critical of corruption

6. **Central role of nepotism in corruption belief network**
   - Nepotism bridges all other corruption-related attitudes

---

## 6. Generated Outputs

### 6.1 Figures (9 total)

| File | Description |
|------|-------------|
| `fig_prevalence.pdf` | Bar plot of key outcome prevalences with 95% CIs |
| `fig_corruption_definitions.pdf` | Horizontal bar chart of corruption definition endorsement |
| `fig_gender_comparison.pdf` | Gender comparison for corruption justification |
| `fig_age_distribution.pdf` | Histogram of respondent ages |
| `fig_lca_profiles.pdf` | **LCA class profiles - item probabilities by class** |
| `fig_lca_model_selection.pdf` | **LCA model selection (BIC/entropy elbow plot)** |
| `fig_lca_demographics.pdf` | **Demographic characteristics by LCA class** |
| `fig_network.pdf` | **Corruption attitude network graph** |
| `fig_centrality.pdf` | **Network centrality metrics comparison** |

### 6.2 LaTeX Tables (6 total)

| File | Description |
|------|-------------|
| `table1_sample_characteristics.tex` | Table 1: Sample demographics |
| `table2_prevalence.tex` | Table 2: Prevalence estimates with CIs |
| `table3_bivariate.tex` | Table 3: Bivariate association tests |
| `table4_corruption_definitions.tex` | Table 4: Corruption definition endorsement |
| `table5_lca_profiles.tex` | **Table 5: LCA class profiles (2-class solution)** |
| `table6_network_centrality.tex` | **Table 6: Network centrality metrics** |

### 6.3 Using Tables in LaTeX

```latex
\documentclass{article}
\usepackage{booktabs}

\begin{document}

% Include generated tables
\input{table1_sample_characteristics.tex}
\input{table2_prevalence.tex}
\input{table3_bivariate.tex}
\input{table4_corruption_definitions.tex}

\end{document}
```

---

## 7. Future Development

### 7.1 Implemented Advanced Analyses ✓

1. ~~**Latent Class Analysis**~~ ✓ COMPLETED
   - 2-class solution identified ("Narrow Definers" vs "Broad Definers")
   - Custom EM implementation with multiple random starts
   - Model selection via BIC and entropy

2. ~~**Network Analysis**~~ ✓ COMPLETED
   - Correlation-based network with centrality metrics
   - Community detection via greedy modularity
   - Visualization of belief network structure

### 7.2 Remaining Enhancements

1. **Multivariate Analysis**
   - Logistic regression for corruption justification
   - Multinomial regression for help source preference
   - Ordinal regression for grading bias perception

2. **Bayesian Analysis**
   - Bayesian logistic regression with weakly informative priors
   - Full posterior distributions for uncertainty quantification

3. **Mediation Analysis**
   - Gender → Discrimination → Corruption Justification pathway

4. **Interactive Dashboard**
   - Streamlit-based exploration tool
   - Filterable visualizations

### 7.3 Known Limitations

- Sexual harassment analysis limited by low prevalence (n=8)
- Single institution sample limits generalizability
- Cross-sectional design prevents causal inference
- Entropy for LCA (0.711) below ideal threshold (0.8) suggests some classification uncertainty

---

## 8. Reproducibility

### 8.1 Running the Analysis

```bash
# Clone repository
cd knu_conflict

# Install dependencies
pip install -r aisap/requirements.txt

# Run complete pipeline
python -m aisap.pipeline

# Check outputs
ls aisap/outputs/figures/
ls aisap/outputs/tables/
cat aisap/outputs/reports/analysis_summary.txt
```

### 8.2 Random Seed

All random operations use seed `42` (configurable in `config/settings.py`).

### 8.3 Software Versions

- Python: 3.11+
- pandas: ≥2.0.0
- scipy: ≥1.11.0
- matplotlib: ≥3.7.0

---

## 9. Contact & Attribution

This platform was developed using Claude Code (claude.ai/code) by Anthropic.

For questions about the research methodology or findings, consult the principal investigator of the survey study.

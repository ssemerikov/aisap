"""
AISAP Main Analysis Pipeline
Runs complete analysis and generates all outputs for LaTeX paper
"""

import sys
from pathlib import Path
import logging
from datetime import datetime
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aisap.src.ingestion.parser import UkrainianSurveyParser, load_survey_data
from aisap.src.analysis.descriptive import DescriptiveAnalyzer, run_descriptive_analysis
from aisap.src.analysis.bivariate import BivariateAnalyzer, run_bivariate_analysis
from aisap.src.visualization.plots import PublicationPlotter, generate_all_figures
from aisap.src.reporting.latex_tables import LaTeXTableGenerator, generate_all_tables

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AnalysisPipeline:
    """
    Complete analysis pipeline for survey data.
    """

    def __init__(self, data_path: Optional[Path] = None, output_dir: Optional[Path] = None):
        self.data_path = data_path or Path("data/2025_Урегулювання конфліктних ситуацій.xlsx")
        self.output_dir = output_dir or Path("aisap/outputs")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Create subdirectories
        (self.output_dir / "figures").mkdir(exist_ok=True)
        (self.output_dir / "tables").mkdir(exist_ok=True)
        (self.output_dir / "reports").mkdir(exist_ok=True)

        self.results: Dict[str, Any] = {}

    def run(self) -> Dict[str, Any]:
        """
        Execute complete analysis pipeline.
        """
        logger.info("=" * 60)
        logger.info("AISAP Analysis Pipeline")
        logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        # Stage 1: Data Ingestion
        logger.info("\n[Stage 1/5] Data Ingestion")
        df, ingestion_report = self._stage_ingest()
        self.results['ingestion'] = ingestion_report

        # Stage 2: Descriptive Analysis
        logger.info("\n[Stage 2/5] Descriptive Analysis")
        descriptive_results = self._stage_descriptive(df)
        self.results['descriptive'] = descriptive_results

        # Stage 3: Bivariate Analysis
        logger.info("\n[Stage 3/5] Bivariate Analysis")
        bivariate_results = self._stage_bivariate(df)
        self.results['bivariate'] = bivariate_results

        # Stage 4: Visualization
        logger.info("\n[Stage 4/5] Generating Figures")
        figures = self._stage_visualize(df, descriptive_results)
        self.results['figures'] = figures

        # Stage 5: LaTeX Tables
        logger.info("\n[Stage 5/5] Generating LaTeX Tables")
        tables = self._stage_tables(df, descriptive_results, bivariate_results)
        self.results['tables'] = tables

        # Generate summary report
        self._generate_summary_report()

        logger.info("\n" + "=" * 60)
        logger.info("Pipeline completed successfully!")
        logger.info(f"Outputs saved to: {self.output_dir}")
        logger.info("=" * 60)

        return self.results

    def _stage_ingest(self):
        """Load and parse survey data"""
        df, report = load_survey_data(self.data_path)

        logger.info(f"  Loaded {report.valid_rows} valid responses")
        logger.info(f"  Columns: {len(df.columns)}")

        # Print column summary
        logger.info(f"  Key variables encoded:")
        for col in ['gender', 'age', 'discrimination_experienced', 'sexual_harassment', 'corruption_justified']:
            if col in df.columns:
                non_null = df[col].notna().sum()
                logger.info(f"    - {col}: {non_null} non-null values")

        return df, report

    def _stage_descriptive(self, df):
        """Run descriptive analysis"""
        results = run_descriptive_analysis(df)

        logger.info(f"  Sample characteristics generated")
        logger.info(f"  Prevalence estimates: {len(results.prevalence_estimates)}")

        # Print key prevalences
        for p in results.prevalence_estimates[:5]:
            logger.info(f"    - {p.variable}: {p.prevalence * 100:.1f}% [{p.ci_low * 100:.1f}, {p.ci_high * 100:.1f}]")

        return results

    def _stage_bivariate(self, df):
        """Run bivariate analysis"""
        results = run_bivariate_analysis(df)

        logger.info(f"  Chi-square tests: {len(results['chi_square'])}")
        logger.info(f"  T-tests: {len(results['t_tests'])}")

        # Print significant results
        for r in results['chi_square']:
            sig = "*" if r.p_value < 0.05 else ""
            logger.info(f"    - {r.var1} × {r.var2}: χ²={r.chi2:.2f}, p={r.p_value:.3f}{sig}")

        return results

    def _stage_visualize(self, df, descriptive_results):
        """Generate all figures"""
        figures = generate_all_figures(
            df,
            descriptive_results.prevalence_estimates,
            self.output_dir / "figures"
        )

        logger.info(f"  Generated {len(figures)} figures:")
        for name, path in figures.items():
            logger.info(f"    - {name}: {path.name}")

        return figures

    def _stage_tables(self, df, descriptive_results, bivariate_results):
        """Generate LaTeX tables"""
        tables = generate_all_tables(
            df,
            descriptive_results.prevalence_estimates,
            bivariate_results,
            self.output_dir / "tables"
        )

        logger.info(f"  Generated {len(tables)} LaTeX tables")

        return tables

    def _generate_summary_report(self):
        """Generate summary report"""
        report_path = self.output_dir / "reports" / "analysis_summary.txt"

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("AISAP Analysis Summary Report\n")
            f.write("=" * 50 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            # Ingestion
            if 'ingestion' in self.results:
                f.write("DATA INGESTION\n")
                f.write("-" * 30 + "\n")
                f.write(f"Valid responses: {self.results['ingestion'].valid_rows}\n")
                f.write(f"Raw rows: {self.results['ingestion'].raw_rows}\n\n")

            # Descriptive
            if 'descriptive' in self.results:
                f.write("KEY PREVALENCES\n")
                f.write("-" * 30 + "\n")
                for p in self.results['descriptive'].prevalence_estimates:
                    f.write(f"{p.variable}: {p.prevalence * 100:.1f}% (95% CI [{p.ci_low * 100:.1f}%, {p.ci_high * 100:.1f}%])\n")
                f.write("\n")

            # Figures
            if 'figures' in self.results:
                f.write("GENERATED FIGURES\n")
                f.write("-" * 30 + "\n")
                for name, path in self.results['figures'].items():
                    f.write(f"- {name}: {path}\n")
                f.write("\n")

            # Tables
            if 'tables' in self.results:
                f.write("GENERATED TABLES\n")
                f.write("-" * 30 + "\n")
                for name in self.results['tables'].keys():
                    f.write(f"- {name}\n")

        logger.info(f"  Summary report saved to {report_path}")


def main():
    """Main entry point"""
    # Check if data file exists
    data_path = Path("data/2025_Урегулювання конфліктних ситуацій.xlsx")
    if not data_path.exists():
        logger.error(f"Data file not found: {data_path}")
        return 1

    # Run pipeline
    pipeline = AnalysisPipeline(data_path)
    results = pipeline.run()

    return 0


if __name__ == "__main__":
    sys.exit(main())

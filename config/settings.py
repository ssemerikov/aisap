"""
AISAP Configuration Settings
Pydantic-based configuration with validation
"""

from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
import yaml


class AnalysisParams(BaseModel):
    """Parameters for statistical analysis"""
    confidence_level: float = Field(default=0.95, ge=0.8, le=0.99)
    bootstrap_n: int = Field(default=2000, ge=100)
    random_seed: int = Field(default=42)
    n_imputations: int = Field(default=20, ge=5)
    lca_max_classes: int = Field(default=6, ge=2)


class VisualizationParams(BaseModel):
    """Parameters for visualization"""
    dpi: int = Field(default=300)
    figure_width: float = Field(default=6.5)
    figure_height: float = Field(default=4.5)
    font_family: str = Field(default="Times New Roman")
    font_size: int = Field(default=12)
    output_format: str = Field(default="pdf")  # pdf, png, tiff, eps


class OutputParams(BaseModel):
    """Output configuration"""
    latex_enabled: bool = True
    word_enabled: bool = True
    figures_dir: str = "outputs/figures"
    tables_dir: str = "outputs/tables"
    reports_dir: str = "outputs/reports"


class Settings(BaseSettings):
    """Main application settings"""

    # Project paths
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent)
    data_path: Path = Field(default=Path("data/2025_Урегулювання конфліктних ситуацій.xlsx"))
    codebook_path: Path = Field(default=Path("aisap/config/variable_codebook.yaml"))

    # Analysis parameters
    analysis: AnalysisParams = Field(default_factory=AnalysisParams)
    visualization: VisualizationParams = Field(default_factory=VisualizationParams)
    output: OutputParams = Field(default_factory=OutputParams)

    # Journal style
    journal_style: str = Field(default="apa")  # apa, nature, higher_ed

    class Config:
        env_prefix = "AISAP_"

    def get_data_path(self) -> Path:
        """Get absolute data path"""
        return self.project_root / self.data_path

    def get_codebook_path(self) -> Path:
        """Get absolute codebook path"""
        return self.project_root / self.codebook_path

    def get_output_dir(self, subdir: str = "") -> Path:
        """Get output directory path"""
        base = self.project_root / "aisap" / "outputs"
        if subdir:
            return base / subdir
        return base


def load_codebook(path: Optional[Path] = None) -> dict:
    """Load variable codebook from YAML"""
    settings = Settings()
    codebook_path = path or settings.get_codebook_path()

    with open(codebook_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


# Global settings instance
settings = Settings()

"""Application configuration for DermaScan AI stateless FastAPI backend."""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent

CLASS_ORDER: list[str] = ["ACK", "BCC", "MEL", "NEV", "SCC", "SEK"]
MAX_IMAGE_BYTES: int = 5 * 1024 * 1024  # 5 MB
DEFAULT_FUSION_WEIGHTS: dict[str, float] = {"cnn": 0.65, "lgbm": 0.35}


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    app_name: str = "DermaScan AI API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    use_mock_models: bool = False
    artifacts_dir: Path = BACKEND_ROOT / "artifacts"
    fixtures_dir: Path = REPO_ROOT / "docs" / "project-kit" / "fixtures"
    cors_allow_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


def get_settings() -> Settings:
    """Create a fresh Settings instance reading current environment variables."""
    return Settings()

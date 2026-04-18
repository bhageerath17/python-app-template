"""Application configuration from .env and config.toml."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load config.toml if it exists
_config: dict = {}
_config_path = PROJECT_ROOT / "config.toml"
if _config_path.exists():
    if sys.version_info >= (3, 12):
        import tomllib
    else:
        import tomli as tomllib
    _config = tomllib.loads(_config_path.read_text())


@dataclass(frozen=True)
class Settings:
    """Immutable app settings. Override via .env or config.toml."""

    app_env: str = os.getenv("APP_ENV", "development")
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    api_key: str = os.getenv("API_KEY", "")
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{PROJECT_ROOT / 'data' / 'app.db'}")
    data_dir: Path = PROJECT_ROOT / "data"
    config: dict = field(default_factory=lambda: _config)

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


settings = Settings()

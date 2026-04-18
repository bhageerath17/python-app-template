"""Test configuration loading."""

from app.config import settings


def test_settings_defaults():
    assert settings.app_env == "development"
    assert settings.is_production is False
    assert settings.data_dir.name == "data"


def test_settings_frozen():
    import dataclasses
    assert dataclasses.is_dataclass(settings)

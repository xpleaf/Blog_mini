import os
import tempfile
import pytest


@pytest.fixture
def temp_dir():
    """Create a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def mock_config(monkeypatch):
    """Mock configuration values."""
    def _mock_config(key, value):
        monkeypatch.setattr(f'config.Config.{key}', value)
    return _mock_config


@pytest.fixture(autouse=True)
def reset_environment(monkeypatch):
    """Reset environment variables for each test."""
    monkeypatch.setenv('FLASK_CONFIG', 'testing')
    monkeypatch.setenv('DATABASE_URL', 'sqlite:///:memory:')
import pytest
from pydantic import ValidationError

from sovereign_ai.config import Settings


def test_defaults():
    s = Settings(_env_file=None)
    assert s.environment == "dev"
    assert s.log_level == "INFO"
    assert s.default_provider == "mock"


def test_environment_override(monkeypatch):
    monkeypatch.setenv("SOVEREIGNAI_ENVIRONMENT", "prod")
    assert Settings(_env_file=None).environment == "prod"


def test_invalid_value_is_rejected(monkeypatch):
    monkeypatch.setenv("SOVEREIGNAI_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)

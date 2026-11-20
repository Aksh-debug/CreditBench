"""Tests for application configuration."""

from pathlib import Path

import pytest

from creditbench.config import Settings, get_settings


def test_default_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EVAL_API_KEY", raising=False)
    monkeypatch.delenv("CREDITSENSE_URL", raising=False)
    settings = Settings(_env_file=None)
    assert settings.creditsense_url == "http://localhost:3000"
    assert settings.eval_api_key == "test-eval-key-12345"
    assert settings.sut_timeout_seconds == 60.0
    assert settings.sut_max_retries == 3
    assert settings.sut_max_concurrency == 5
    assert settings.sut_cache_enabled is True
    assert settings.sut_cache_dir == Path(".cache/sut_responses")
    assert settings.runs_dir == Path("runs")
    assert settings.reports_dir == Path("reports")


def test_get_settings_singleton() -> None:
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2


def test_settings_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CREDITSENSE_URL", "http://custom-host:8080")
    monkeypatch.setenv("EVAL_API_KEY", "custom-secret")
    monkeypatch.setenv("SUT_MAX_CONCURRENCY", "10")

    settings = Settings()
    assert settings.creditsense_url == "http://custom-host:8080"
    assert settings.eval_api_key == "custom-secret"
    assert settings.sut_max_concurrency == 10

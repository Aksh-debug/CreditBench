"""Application configuration managed via pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """CreditBench environment settings and operational parameters."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # System Under Test (SUT) Connection
    creditsense_url: str = Field(
        default="http://localhost:3000",
        description="Base URL of the running CreditSense instance",
    )
    eval_api_key: str = Field(
        default="test-eval-key-12345",
        description="Secret key passed in x-api-key header for eval routes",
    )

    # SUT Client Tuning
    sut_timeout_seconds: float = Field(
        default=60.0,
        description="HTTP request timeout in seconds for SUT pipeline operations",
    )
    sut_max_retries: int = Field(
        default=3,
        description="Maximum retry attempts on transient network or server errors",
    )
    sut_max_concurrency: int = Field(
        default=5,
        description="Maximum concurrent HTTP requests allowed against CreditSense",
    )
    sut_cache_enabled: bool = Field(
        default=True,
        description="Whether on-disk response caching is enabled for SUT calls",
    )
    sut_cache_dir: Path = Field(
        default=Path(".cache/sut_responses"),
        description="Directory where cached HTTP responses are stored",
    )

    # Output & Run Storage
    runs_dir: Path = Field(
        default=Path("runs"),
        description="Directory for raw run records and execution artifacts",
    )
    reports_dir: Path = Field(
        default=Path("reports"),
        description="Directory where committed benchmark reports are generated",
    )

    # LLM Judge Configuration (used in later phases)
    judge_provider: str = Field(
        default="gemini",
        description="Provider name for evaluation judge model",
    )
    judge_model: str = Field(
        default="gemini-2.5-flash",
        description="Model identifier for subjective quality judging",
    )
    judge_api_key: str = Field(
        default="",
        description="API key for judge provider",
    )
    judge_cache_enabled: bool = Field(
        default=True,
        description="Whether on-disk response caching is enabled for judge calls",
    )
    judge_cache_dir: Path = Field(
        default=Path(".cache/judge_responses"),
        description="Directory where cached judge LLM responses are stored",
    )
    judge_timeout_seconds: float = Field(
        default=120.0,
        description="Timeout in seconds for judge LLM API calls",
    )
    judge_thinking_level: str = Field(
        default="minimal",
        description="Thinking level for Gemini judge models (minimal, low, medium, high)",
    )
    judge_temperature: float = Field(
        default=0.0,
        description="Temperature for judge completions (0.0 for deterministic evaluation)",
    )

    # Langfuse Observability & Online Evaluation Settings
    langfuse_public_key: str = Field(
        default="",
        description="Langfuse public API key for trace querying and scoring",
    )
    langfuse_secret_key: str = Field(
        default="",
        description="Langfuse secret API key",
    )
    langfuse_host: str = Field(
        default="https://cloud.langfuse.com",
        description="Langfuse instance host URL",
    )
    online_eval_sample_size: int = Field(
        default=20,
        description="Number of recent production traces to sample for online evaluation",
    )
    online_eval_threshold: float = Field(
        default=0.70,
        description="Minimum acceptable rolling RAG triad average before alerting",
    )
    online_eval_lookback_hours: int = Field(
        default=24,
        description="Lookback window in hours for sampling production traces",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached singleton instance of Settings."""
    return Settings()

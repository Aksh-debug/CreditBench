"""HTTP client implementing the SystemUnderTest protocol for CreditSense."""

import asyncio
import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import structlog

from creditbench.config import Settings, get_settings
from creditbench.exceptions import (
    SUTAuthError,
    SUTConnectionError,
    SUTDailyLimitError,
    SUTError,
    SUTResponseError,
    SUTTimeoutError,
)
from creditbench.models import (
    PipelineInput,
    PipelineTrace,
    PolicyChunkSummary,
)
from creditbench.sut.protocol import SystemUnderTest

logger = structlog.get_logger(__name__)


def _parse_duration_seconds(duration_str: str) -> float | None:
    """Parse duration string like '2m20.4s', '1h5m', or '432ms' into total seconds."""
    if not duration_str or duration_str == "unknown":
        return None
    s = duration_str.lower()
    if s.endswith("ms") and not re.search(r"[hms].*ms", s):
        ms_match = re.fullmatch(r"(\d+(?:\.\d+)?)ms", s.strip())
        if ms_match:
            return float(ms_match.group(1)) / 1000.0
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*([hms])", s)
    if not matches:
        return None
    total = 0.0
    for val_str, unit in matches:
        val = float(val_str)
        if unit == "h":
            total += val * 3600.0
        elif unit == "m":
            total += val * 60.0
        elif unit == "s":
            total += val
    return total


def _classify_quota_error(
    status_code: int, response_text: str, retry_after_seconds: float | None
) -> tuple[SUTDailyLimitError | None, float | None]:
    """Detect daily/trial quota limits. Returns (error, reset_seconds)."""
    lower = response_text.lower()
    reset_match = re.search(
        r"try again in\s+([0-9]+(?:\.[0-9]+)?[hms][0-9a-zA-Z.]*)",
        response_text,
        re.IGNORECASE,
    )
    reset_seconds: float | None = None
    if reset_match:
        reset_in = reset_match.group(1).rstrip(".")
        reset_seconds = _parse_duration_seconds(reset_in)
    elif retry_after_seconds is not None:
        reset_seconds = retry_after_seconds
        if retry_after_seconds >= 60:
            reset_in = f"{retry_after_seconds / 60:.1f}m"
        else:
            reset_in = f"{int(retry_after_seconds)}s"
    else:
        reset_in = "unknown"

    if status_code >= 400 and ("trial key" in lower or (status_code == 429 and "cohere" in lower)):
        return (
            SUTDailyLimitError(
                f"Cohere quota limit reached (status: {status_code}): {response_text}",
                provider="Cohere",
                reset_in=reset_in,
                status_code=status_code,
                response_body=response_text,
            ),
            reset_seconds,
        )

    if status_code == 429:
        is_daily_kw = any(k in lower for k in ("tokens per day", "requests per day")) or bool(
            re.search(r"\b(?:tpd|rpd)\b", lower)
        )
        is_long_retry = retry_after_seconds is not None and retry_after_seconds > 600.0
        if is_daily_kw or is_long_retry:
            return (
                SUTDailyLimitError(
                    f"Groq daily limit reached (status: 429): {response_text}",
                    provider="Groq",
                    reset_in=reset_in,
                    status_code=429,
                    response_body=response_text,
                ),
                reset_seconds,
            )

    return None, None


def _is_db_connection_error(status_code: int, response_text: str) -> bool:
    """Return True if HTTP 500 indicates a Neon/Prisma database connection failure."""
    if status_code != 500:
        return False
    lower = response_text.lower()
    return "can't reach database server" in lower or "prisma" in lower


class CreditSenseHttpClient(SystemUnderTest):
    """Resilient HTTP client for CreditSense with caching, retries, and concurrency limits."""

    def __init__(
        self,
        settings: Settings | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._external_client = client is not None
        self._client = client or httpx.AsyncClient(
            base_url=self.settings.creditsense_url,
            timeout=httpx.Timeout(self.settings.sut_timeout_seconds),
            headers={"x-api-key": self.settings.eval_api_key},
        )
        self._semaphore = asyncio.Semaphore(self.settings.sut_max_concurrency)
        self._sut_git_sha: str = ""
        self._sut_config_fingerprint: str = ""
        self._metadata_fetched: bool = False
        self.on_rate_limit_wait: Callable[[str, float], None] | None = None

    async def close(self) -> None:
        """Close the underlying HTTP client if created internally."""
        if not self._external_client:
            await self._client.aclose()

    async def __aenter__(self) -> "CreditSenseHttpClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    def _get_cache_path(self, endpoint: str, payload: dict[str, Any]) -> Path:
        """Compute deterministic on-disk cache path for a request, scoped to SUT version."""
        serialized = json.dumps(payload, sort_keys=True, default=str)
        version_prefix = f"{self._sut_git_sha}:{self._sut_config_fingerprint}:"
        key = hashlib.sha256(f"{version_prefix}{endpoint}:{serialized}".encode()).hexdigest()
        return self.settings.sut_cache_dir / f"{key}.json"

    def _read_cache(self, cache_path: Path) -> dict[str, Any] | None:
        """Read cached response if caching is enabled and file exists."""
        if not self.settings.sut_cache_enabled or not cache_path.exists():
            return None
        try:
            with open(cache_path, encoding="utf-8") as f:
                data: dict[str, Any] = json.load(f)
                return data
        except Exception as e:
            logger.warning("sut_cache_read_failed", path=str(cache_path), error=str(e))
            return None

    def _write_cache(self, cache_path: Path, data: dict[str, Any]) -> None:
        """Write response payload to cache path."""
        if not self.settings.sut_cache_enabled:
            return
        try:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.warning("sut_cache_write_failed", path=str(cache_path), error=str(e))

    async def _post_with_retry(
        self, endpoint: str, payload: dict[str, Any], use_cache: bool = True
    ) -> dict[str, Any]:
        """Execute POST request with concurrency throttling, caching, and retries on 429 only."""
        cache_path = self._get_cache_path(endpoint, payload)
        if use_cache:
            cached = self._read_cache(cache_path)
            if cached is not None:
                logger.debug("sut_cache_hit", endpoint=endpoint, path=str(cache_path))
                return {**cached, "fromCache": True}

        max_attempts = 6
        max_db_retries = 4
        groq_attempt = 0
        db_retries = 0
        async with self._semaphore:
            while True:
                try:
                    logger.debug(
                        "sut_request_send",
                        endpoint=endpoint,
                        attempt=groq_attempt + 1,
                    )
                    res = await self._client.post(endpoint, json=payload)
                except httpx.TimeoutException as e:
                    logger.warning("sut_timeout", endpoint=endpoint, error=str(e))
                    raise SUTTimeoutError(f"Request to {endpoint} timed out") from e
                except httpx.NetworkError as e:
                    logger.warning("sut_connection_error", endpoint=endpoint, error=str(e))
                    raise SUTConnectionError(f"Failed to connect to SUT at {endpoint}") from e

                if res.status_code == 429:
                    groq_attempt += 1
                    retry_after_str = res.headers.get("retry-after")
                    parsed_retry_after: float | None = None
                    if retry_after_str:
                        try:
                            parsed_retry_after = float(retry_after_str)
                        except ValueError:
                            parsed_retry_after = None

                    daily_err, reset_seconds = _classify_quota_error(
                        429, res.text, parsed_retry_after
                    )
                    if daily_err is not None:
                        if (
                            daily_err.provider == "Groq"
                            and reset_seconds is not None
                            and reset_seconds <= 600.0
                        ):
                            if groq_attempt >= max_attempts:
                                raise SUTError(f"Max retries exhausted for {endpoint}")
                            wait_s = reset_seconds + 30.0
                            logger.warning(
                                "sut_daily_limit_short_wait",
                                provider=daily_err.provider,
                                reset_in=daily_err.reset_in,
                                wait_seconds=round(wait_s, 1),
                                endpoint=endpoint,
                            )
                            if self.on_rate_limit_wait is not None:
                                self.on_rate_limit_wait(daily_err.provider, wait_s)
                            await asyncio.sleep(wait_s)
                            if wait_s > 120.0:
                                await self.wake_database()
                            continue
                        logger.warning(
                            "sut_daily_limit_reached",
                            provider=daily_err.provider,
                            reset_in=daily_err.reset_in,
                            endpoint=endpoint,
                        )
                        raise daily_err

                    if groq_attempt >= max_attempts:
                        logger.error(
                            "sut_rate_limit_exhausted",
                            endpoint=endpoint,
                            attempts=groq_attempt,
                        )
                        raise SUTResponseError(
                            f"SUT rate limit exceeded for {endpoint}",
                            status_code=429,
                            response_body=res.text,
                        )

                    wait_seconds = (
                        parsed_retry_after
                        if parsed_retry_after is not None
                        else min(1.0 * (2.0 ** (groq_attempt - 1)), 60.0)
                    )

                    logger.warning(
                        "sut_rate_limited",
                        endpoint=endpoint,
                        attempt=groq_attempt,
                        wait_seconds=wait_seconds,
                    )
                    await asyncio.sleep(wait_seconds)
                    if wait_seconds > 120.0:
                        await self.wake_database()
                    continue

                if res.status_code in (401, 403):
                    raise SUTAuthError(f"Authentication failed for {endpoint}: {res.text}")

                if _is_db_connection_error(res.status_code, res.text):
                    if db_retries < max_db_retries:
                        db_retries += 1
                        logger.warning(
                            "sut_db_connection_retry",
                            endpoint=endpoint,
                            db_retry=db_retries,
                            max_db_retries=max_db_retries,
                            wait_seconds=15.0,
                        )
                        await asyncio.sleep(15.0)
                        continue
                    raise SUTResponseError(
                        f"SUT error response for {endpoint}",
                        status_code=res.status_code,
                        response_body=res.text,
                    )

                if res.status_code >= 400:
                    daily_err, _ = _classify_quota_error(res.status_code, res.text, None)
                    if daily_err is not None:
                        logger.warning(
                            "sut_daily_limit_reached",
                            provider=daily_err.provider,
                            reset_in=daily_err.reset_in,
                            endpoint=endpoint,
                        )
                        raise daily_err
                    raise SUTResponseError(
                        f"SUT error response for {endpoint}",
                        status_code=res.status_code,
                        response_body=res.text,
                    )

                data: dict[str, Any] = res.json()
                if use_cache:
                    self._write_cache(cache_path, data)
                return {**data, "fromCache": False}

    async def run_pipeline(
        self, input_data: PipelineInput, use_cache: bool = True
    ) -> PipelineTrace:
        """Run the underwriting pipeline statelessly on CreditSense."""
        payload = input_data.model_dump(by_alias=True, exclude_none=True)
        data = await self._post_with_retry("/api/eval/run", payload, use_cache=use_cache)
        return PipelineTrace.model_validate(data)

    async def get_policy_chunks(self) -> list[PolicyChunkSummary]:
        """Fetch indexed policy chunks from /api/eval/policy."""
        try:
            res = await self._client.get("/api/eval/policy")
        except httpx.TimeoutException as e:
            raise SUTTimeoutError("Timed out loading policy chunks") from e
        except httpx.NetworkError as e:
            raise SUTConnectionError("Failed connecting to policy endpoint") from e

        if res.status_code in (401, 403):
            raise SUTAuthError(f"Authentication failed fetching policy: {res.text}")
        if res.status_code != 200:
            raise SUTResponseError(
                "Policy fetch failed", status_code=res.status_code, response_body=res.text
            )

        data = res.json()
        self._extract_metadata_from_policy_response(data)
        chunks_raw = data.get("chunks", [])
        return [PolicyChunkSummary.model_validate(c) for c in chunks_raw]

    def _extract_metadata_from_policy_response(self, data: dict[str, Any]) -> None:
        """Extract gitSha and configFingerprint from /api/eval/policy response."""
        self._sut_git_sha = str(data.get("gitSha") or data.get("git_sha") or "unknown")
        fp = str(data.get("configFingerprint") or data.get("config_fingerprint") or "")
        if not fp:
            chunks = data.get("chunks")
            if chunks is not None:
                fp = hashlib.sha256(
                    json.dumps(chunks, sort_keys=True, default=str).encode()
                ).hexdigest()
            else:
                fp = "unknown"
        self._sut_config_fingerprint = fp
        self._metadata_fetched = True

    async def fetch_sut_metadata(self) -> tuple[str, str]:
        """Fetch CreditSense git SHA and config fingerprint once from /api/eval/policy."""
        if self._metadata_fetched:
            return self._sut_git_sha, self._sut_config_fingerprint
        try:
            res = await self._client.get("/api/eval/policy")
            if res.status_code == 200:
                self._extract_metadata_from_policy_response(res.json())
                return self._sut_git_sha, self._sut_config_fingerprint
        except Exception as e:
            logger.debug("fetch_sut_metadata_failed", error=str(e))
        return self._sut_git_sha or "unknown", self._sut_config_fingerprint or "unknown"

    async def get_sut_git_sha(self) -> str:
        """Fetch git commit SHA reported by CreditSense /api/eval/policy."""
        if self._sut_git_sha:
            return self._sut_git_sha
        sha, _ = await self.fetch_sut_metadata()
        return sha

    async def wake_database(
        self, max_attempts: int = 5, interval_seconds: float = 10.0
    ) -> bool:
        """Wake Neon/Prisma DB via GET /api/eval/policy up to 5 times, 10s apart."""
        for attempt in range(1, max_attempts + 1):
            try:
                res = await self._client.get("/api/eval/policy")
                if res.status_code == 200:
                    return True
            except Exception as e:
                logger.debug("wake_database_attempt_failed", attempt=attempt, error=str(e))
            if attempt < max_attempts:
                await asyncio.sleep(interval_seconds)
        logger.warning("wake_database_failed", max_attempts=max_attempts)
        return False

    async def ping(self) -> bool:
        """Ping the SUT to verify readiness."""
        try:
            res = await self._client.get("/api/eval")
            if res.status_code == 200:
                return True
            res = await self._client.get("/api/eval/policy")
            return res.status_code == 200
        except Exception:
            return False

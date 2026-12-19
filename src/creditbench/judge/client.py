"""LLM judge client implementations for structured evaluation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, TypeAdapter
from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential

from creditbench.config import Settings, get_settings
from creditbench.exceptions import (
    SUTAuthError,
    SUTConnectionError,
    SUTDailyLimitError,
    SUTResponseError,
    SUTTimeoutError,
)
from creditbench.judge.protocol import JudgeClient

T = TypeVar("T", bound=BaseModel)

JUDGE_PROMPT_VERSION = "v3-batch"


def is_daily_quota_429(status_code: int, response_text: str) -> bool:
    """Return True if an HTTP 429 response indicates a daily quota exhaustion."""
    if status_code != 429:
        return False
    lower = response_text.lower()
    return "per day" in lower or "perday" in lower


class BaseCachedJudgeClient:
    """Base class providing disk caching for judge calls."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.cache_dir = self.settings.judge_cache_dir

    def _get_cache_path(
        self,
        model: str,
        prompt: str,
        schema_name: str,
        prompt_version: str = JUDGE_PROMPT_VERSION,
    ) -> Path:
        key_content = f"{model}:{prompt_version}:{schema_name}:{prompt}"
        key_hash = hashlib.sha256(key_content.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{key_hash}.json"

    def _read_cache(self, path: Path) -> dict[str, Any] | None:
        if not self.settings.judge_cache_enabled or not path.exists():
            return None
        try:
            with open(path, encoding="utf-8") as f:
                data: dict[str, Any] = json.load(f)
                return data
        except Exception:
            return None

    def _write_cache(self, path: Path, data: dict[str, Any]) -> None:
        if not self.settings.judge_cache_enabled:
            return
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass


class GeminiJudgeClient(BaseCachedJudgeClient, JudgeClient):
    """Judge client using Google Gemini REST API with structured JSON output."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        super().__init__(settings=settings)
        self.api_key = api_key or self.settings.judge_api_key
        self.model = model or self.settings.judge_model
        self.thinking_level = self.settings.judge_thinking_level
        self.client = httpx.AsyncClient(timeout=self.settings.judge_timeout_seconds)

    def _build_generation_config(
        self,
        temperature: float,
        response_schema: dict[str, Any],
    ) -> dict[str, Any]:
        cfg: dict[str, Any] = {
            "temperature": temperature,
            "responseMimeType": "application/json",
            "responseSchema": response_schema,
        }
        if self.thinking_level:
            cfg["thinkingConfig"] = {"thinkingLevel": self.thinking_level}
        return cfg

    async def _post_generate_content(self, payload: dict[str, Any]) -> tuple[str, int, str]:
        """Post a generateContent request with retries on transient errors only."""
        if not self.api_key:
            raise SUTAuthError("GEMINI_API_KEY / judge_api_key is required for GeminiJudgeClient")

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        retrying = AsyncRetrying(
            stop=stop_after_attempt(2),
            wait=wait_exponential(multiplier=10.0, min=10.0, max=60.0),
            retry=retry_if_exception_type((SUTTimeoutError, SUTConnectionError)),
            reraise=True,
        )

        async for attempt in retrying:
            with attempt:
                try:
                    res = await self.client.post(url, json=payload)
                except httpx.TimeoutException as e:
                    raise SUTTimeoutError("Gemini judge call timed out") from e
                except httpx.NetworkError as e:
                    raise SUTConnectionError("Failed connecting to Gemini judge API") from e

                if res.status_code in (401, 403):
                    raise SUTAuthError(f"Gemini API auth failed: {res.text}")
                if is_daily_quota_429(res.status_code, res.text):
                    raise SUTDailyLimitError(
                        "Gemini daily quota exhausted",
                        provider="Gemini",
                        reset_in="24h (daily quota)",
                        status_code=429,
                        response_body=res.text,
                    )
                if res.status_code in (429, 500, 502, 503, 504):
                    raise SUTConnectionError(
                        f"Gemini transient error (status: {res.status_code}): {res.text}"
                    )
                if res.status_code >= 400:
                    raise SUTResponseError(
                        "Gemini judge error response",
                        status_code=res.status_code,
                        response_body=res.text,
                    )

                data = res.json()
                try:
                    parts = data["candidates"][0]["content"]["parts"]
                    text_parts = [p["text"] for p in parts if isinstance(p, dict) and "text" in p]
                    candidate = text_parts[-1]
                    found_valid = False
                    for part_text in reversed(text_parts):
                        try:
                            json.loads(part_text)
                            candidate = part_text
                            found_valid = True
                            break
                        except json.JSONDecodeError:
                            continue
                    if not found_valid and len(text_parts) > 1:
                        joined = "".join(text_parts)
                        try:
                            json.loads(joined)
                            candidate = joined
                        except json.JSONDecodeError:
                            pass
                    return candidate, res.status_code, res.text
                except Exception as e:
                    raise SUTResponseError(
                        f"Failed extracting Gemini response text: {data}",
                        status_code=res.status_code,
                        response_body=res.text,
                    ) from e

        raise SUTResponseError("Exhausted retries calling Gemini judge", status_code=500)

    async def evaluate_structured(
        self,
        prompt: str,
        response_model: type[T],
        temperature: float = 0.0,
    ) -> T:
        """Call Gemini API with structured response schema and return validated Pydantic model."""
        cache_path = self._get_cache_path(self.model, prompt, response_model.__name__)
        cached = self._read_cache(cache_path)
        if cached is not None:
            return response_model.model_validate(cached)

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": self._build_generation_config(
                temperature, response_model.model_json_schema()
            ),
        }
        candidate, status_code, raw_text = await self._post_generate_content(payload)
        try:
            parsed_json = json.loads(candidate)
            parsed_with_meta = {
                **parsed_json,
                "judge_model": self.model,
                "thinking_level": self.thinking_level,
            }
            self._write_cache(cache_path, parsed_with_meta)
            return response_model.model_validate(parsed_json)
        except Exception as e:
            raise SUTResponseError(
                f"Failed parsing Gemini structured response: {candidate}",
                status_code=status_code,
                response_body=raw_text,
            ) from e

    async def evaluate_structured_array(
        self,
        prompt: str,
        item_schema: dict[str, Any],
        item_model: type[T],
        temperature: float = 0.0,
    ) -> list[T]:
        """Call Gemini API expecting a JSON array validated against item_model (no batch cache)."""
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": self._build_generation_config(temperature, item_schema),
        }
        candidate, status_code, raw_text = await self._post_generate_content(payload)
        try:
            parsed_json = json.loads(candidate)
            adapter = TypeAdapter(list[item_model])  # type: ignore[valid-type]
            return adapter.validate_python(parsed_json)
        except Exception as e:
            raise SUTResponseError(
                f"Failed parsing Gemini batch array response: {candidate}",
                status_code=status_code,
                response_body=raw_text,
            ) from e


class MockJudgeClient(JudgeClient):
    """Deterministic mock judge client for testing and offline verification."""

    def __init__(self, predefined_responses: dict[str, BaseModel] | None = None) -> None:
        self.predefined = predefined_responses or {}
        self.default_responses: dict[str, Any] = {}

    def set_default(self, model_class: type[BaseModel], response: BaseModel) -> None:
        self.default_responses[model_class.__name__] = response

    async def evaluate_structured(
        self,
        prompt: str,
        response_model: type[T],
        temperature: float = 0.0,
    ) -> T:
        # Check explicit prompt mapping
        for key, resp in self.predefined.items():
            if key in prompt:
                return response_model.model_validate(resp.model_dump())

        # Check default class mapping
        if response_model.__name__ in self.default_responses:
            val = self.default_responses[response_model.__name__]
            return response_model.model_validate(val.model_dump())

        # Generic fallback
        schema = response_model.model_json_schema()
        dummy_data: dict[str, Any] = {}
        for prop, prop_spec in schema.get("properties", {}).items():
            ptype = prop_spec.get("type")
            if ptype == "boolean":
                dummy_data[prop] = True
            elif ptype == "number":
                dummy_data[prop] = 1.0
            elif ptype == "integer":
                dummy_data[prop] = 1
            elif ptype == "array":
                dummy_data[prop] = []
            else:
                dummy_data[prop] = "Mock evaluation reasoning"

        return response_model.model_validate(dummy_data)

    async def evaluate_structured_array(
        self,
        prompt: str,
        item_schema: dict[str, Any],
        item_model: type[T],
        temperature: float = 0.0,
    ) -> list[T]:
        """Return predefined or empty list of item_model for offline batch testing."""
        _ = (prompt, item_schema, temperature)
        if item_model.__name__ in self.default_responses:
            val = self.default_responses[item_model.__name__]
            if isinstance(val, list):
                return [item_model.model_validate(v.model_dump()) for v in val]
        return []

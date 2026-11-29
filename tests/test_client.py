"""Tests for CreditSenseHttpClient using respx mocks."""

from pathlib import Path
from typing import Any

import pytest
import respx
from httpx import Response

from creditbench.config import Settings
from creditbench.exceptions import (
    SUTAuthError,
    SUTDailyLimitError,
    SUTResponseError,
)
from creditbench.models import (
    ApplicationData,
    DocumentData,
    DocumentType,
    PipelineInput,
)
from creditbench.sut.client import CreditSenseHttpClient


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    return Settings(
        creditsense_url="http://mock-creditsense.test",
        eval_api_key="test-key-123",
        sut_timeout_seconds=5.0,
        sut_max_retries=2,
        sut_cache_enabled=True,
        sut_cache_dir=tmp_path / "cache",
    )


@pytest.fixture
def sample_input() -> PipelineInput:
    return PipelineInput(
        application=ApplicationData(
            applicant_name="Test User",
            amount_requested=200000,
            tenure_months=12,
            purpose="Medical",
        ),
        documents=[
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="payslip.txt",
                raw_text="Salary: 60000",
            )
        ],
    )


@pytest.fixture
def mock_trace_dict() -> dict[str, Any]:
    return {
        "application": {
            "applicantName": "Test User",
            "amountRequested": 200000,
            "tenureMonths": 12,
            "purpose": "Medical",
        },
        "extracted": {
            "monthlyIncome": 60000,
            "monthlyObligations": 5000,
            "averageBankBalance": 80000,
            "bouncedPayments": 0,
            "employmentType": "SALARIED",
            "creditScore": 760,
            "notes": "Verified",
        },
        "retrievalQuery": "Medical loan query",
        "retrievedChunks": [
            {
                "id": "c1",
                "title": "FOIR ceiling",
                "content": "FOIR content",
                "distance": 0.1,
            }
        ],
        "reasoning": "Good credit risk",
        "recommendation": "APPROVE",
        "confidence": 92,
        "findings": [],
        "citedPolicyIds": ["c1"],
        "modelUsed": "llama-3.3-70b-versatile",
        "latencies": {
            "extractionMs": 200,
            "retrievalMs": 100,
            "assessmentMs": 500,
            "totalMs": 800,
        },
        "tokenUsage": {
            "promptTokens": 100,
            "completionTokens": 50,
            "totalTokens": 150,
        },
        "configFingerprint": "mock-fingerprint",
    }


@respx.mock
async def test_ping_success(test_settings: Settings) -> None:
    respx.get("http://mock-creditsense.test/api/eval").mock(
        return_value=Response(200, json={"status": "ok"})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        assert await client.ping() is True


@respx.mock
async def test_ping_failure(test_settings: Settings) -> None:
    respx.get("http://mock-creditsense.test/api/eval").mock(
        return_value=Response(500, json={"error": "Internal Server Error"})
    )
    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(401, json={"error": "Unauthorized"})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        assert await client.ping() is False


@respx.mock
async def test_get_policy_chunks(test_settings: Settings) -> None:
    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(
            200,
            json={
                "chunks": [
                    {"id": "c1", "title": "FOIR ceiling"},
                    {"id": "c2", "title": "CIBIL minimum"},
                ]
            },
        )
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        chunks = await client.get_policy_chunks()
        assert len(chunks) == 2
        assert chunks[0].title == "FOIR ceiling"
        assert chunks[1].id == "c2"


@respx.mock
async def test_get_sut_git_sha(test_settings: Settings) -> None:
    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(
            200,
            json={
                "chunks": [],
                "gitSha": "a85cdcddffb4422524d20538c5c4a9606940c75b",
            },
        )
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        sha = await client.get_sut_git_sha()
        assert sha == "a85cdcddffb4422524d20538c5c4a9606940c75b"


@respx.mock
async def test_get_policy_chunks_auth_error(test_settings: Settings) -> None:
    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(401, text="Unauthorized")
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTAuthError):
            await client.get_policy_chunks()


@respx.mock
async def test_run_pipeline_success_and_cache(
    test_settings: Settings, sample_input: PipelineInput, mock_trace_dict: dict[str, Any]
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(200, json=mock_trace_dict)
    )

    async with CreditSenseHttpClient(settings=test_settings) as client:
        # First call: hits the network
        trace1 = await client.run_pipeline(sample_input)
        assert trace1.recommendation == "APPROVE"
        assert trace1.from_cache is False
        assert route.call_count == 1

        # Second identical call: hits the on-disk cache!
        trace2 = await client.run_pipeline(sample_input)
        assert trace2.recommendation == "APPROVE"
        assert trace2.from_cache is True
        assert route.call_count == 1  # Network route was NOT called again


@respx.mock
async def test_run_pipeline_different_sha_is_cache_miss(
    test_settings: Settings, sample_input: PipelineInput, mock_trace_dict: dict[str, Any]
) -> None:
    policy_route = respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        side_effect=[
            Response(200, json={"chunks": [], "gitSha": "sha-v1", "configFingerprint": "fp-1"}),
            Response(200, json={"chunks": [], "gitSha": "sha-v2", "configFingerprint": "fp-1"}),
        ]
    )
    run_route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(200, json=mock_trace_dict)
    )

    async with CreditSenseHttpClient(settings=test_settings) as client1:
        await client1.fetch_sut_metadata()
        t1 = await client1.run_pipeline(sample_input)
        assert t1.from_cache is False
        assert run_route.call_count == 1

        # Same client (same SHA): cache hit
        t2 = await client1.run_pipeline(sample_input)
        assert t2.from_cache is True
        assert run_route.call_count == 1

    async with CreditSenseHttpClient(settings=test_settings) as client2:
        await client2.fetch_sut_metadata()
        # Different SHA: cache miss!
        t3 = await client2.run_pipeline(sample_input)
        assert t3.from_cache is False
        assert run_route.call_count == 2
    assert policy_route.call_count == 2


@respx.mock
async def test_run_pipeline_response_error(
    test_settings: Settings, sample_input: PipelineInput
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(500, json={"error": "Internal Error"})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTResponseError) as exc_info:
            await client.run_pipeline(sample_input)
        assert exc_info.value.status_code == 500
        # Should NOT retry on 500
        assert route.call_count == 1


@respx.mock
async def test_run_pipeline_retry_on_429(
    test_settings: Settings, sample_input: PipelineInput, mock_trace_dict: dict[str, Any]
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(429, headers={"retry-after": "0.01"}, json={"error": "Rate limit"}),
            Response(200, json=mock_trace_dict),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        trace = await client.run_pipeline(sample_input)
        assert trace.recommendation == "APPROVE"
        assert route.call_count == 2


@respx.mock
async def test_run_pipeline_429_exhausted(
    test_settings: Settings, sample_input: PipelineInput
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(429, headers={"retry-after": "0.001"}, json={"error": "Rate limit"})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTResponseError) as exc_info:
            await client.run_pipeline(sample_input)
        assert exc_info.value.status_code == 429
        assert route.call_count == 6


@respx.mock
async def test_run_pipeline_daily_limit_429_does_not_retry(
    test_settings: Settings, sample_input: PipelineInput
) -> None:
    msg = (
        "Rate limit reached on tokens per day (TPD): "
        "Limit 200000, Used 199991. Please try again in 15m30.5s."
    )
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(429, json={"error": msg})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTDailyLimitError) as exc_info:
            await client.run_pipeline(sample_input)
        assert exc_info.value.provider == "Groq"
        assert exc_info.value.reset_in == "15m30.5s"
        assert route.call_count == 1  # Must NOT retry


@respx.mock
async def test_run_pipeline_short_daily_limit_429_waits_and_retries(
    test_settings: Settings,
    sample_input: PipelineInput,
    mock_trace_dict: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(seconds: float) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr("creditbench.sut.client.asyncio.sleep", _fake_sleep)

    msg = (
        "Rate limit reached on tokens per day (TPD): "
        "Limit 200000, Used 199991. Please try again in 2m20.4s."
    )
    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(200, json={"chunks": [], "gitSha": "sha-1"})
    )
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(429, json={"error": msg}),
            Response(200, json=mock_trace_dict),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        trace = await client.run_pipeline(sample_input)
        assert trace.recommendation == "APPROVE"
        assert route.call_count == 2
        assert len(sleep_calls) == 1
        assert sleep_calls[0] == pytest.approx(140.4 + 30.0)


@respx.mock
async def test_run_pipeline_daily_limit_429_twice_in_a_row_pauses(
    test_settings: Settings,
    sample_input: PipelineInput,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(seconds: float) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr("creditbench.sut.client.asyncio.sleep", _fake_sleep)

    respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(200, json={"chunks": [], "gitSha": "sha-1"})
    )
    msg1 = (
        "Rate limit reached on tokens per day (TPD): "
        "Limit 200000, Used 199783. Please try again in 2m10s."
    )
    msg2 = (
        "Rate limit reached on tokens per day (TPD): "
        "Limit 200000, Used 199997. Please try again in 6m52s."
    )
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(429, json={"error": msg1}),
            Response(429, json={"error": msg2}),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTDailyLimitError) as exc_info:
            await client.run_pipeline(sample_input)
        assert exc_info.value.provider == "Groq"
        assert exc_info.value.reset_in == "6m52s"
        assert route.call_count == 2
        assert len(sleep_calls) == 1
        assert sleep_calls[0] == pytest.approx(130.0 + 30.0)


@respx.mock
async def test_run_pipeline_tpm_429_retries(
    test_settings: Settings, sample_input: PipelineInput, mock_trace_dict: dict[str, Any]
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(
                429,
                headers={"retry-after": "0.01"},
                json={"error": "Rate limit reached on tokens per minute (TPM)."},
            ),
            Response(200, json=mock_trace_dict),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        trace = await client.run_pipeline(sample_input)
        assert trace.recommendation == "APPROVE"
        assert route.call_count == 2


@respx.mock
async def test_run_pipeline_cohere_quota_limit(
    test_settings: Settings, sample_input: PipelineInput
) -> None:
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        return_value=Response(429, json={"error": "Cohere trial key limit exceeded"})
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        with pytest.raises(SUTDailyLimitError) as exc_info:
            await client.run_pipeline(sample_input)
        assert exc_info.value.provider == "Cohere"
        assert route.call_count == 1


@respx.mock
async def test_wake_database_retries_until_200(
    test_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(seconds: float) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr("creditbench.sut.client.asyncio.sleep", _fake_sleep)

    policy_route = respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        side_effect=[
            Response(500, json={"error": "DB sleeping"}),
            Response(500, json={"error": "DB waking"}),
            Response(200, json={"chunks": [], "gitSha": "sha-1"}),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        ok = await client.wake_database()
        assert ok is True
        assert policy_route.call_count == 3
        assert sleep_calls == [10.0, 10.0]


@respx.mock
async def test_run_pipeline_db_500_retries_without_counting_against_groq(
    test_settings: Settings,
    sample_input: PipelineInput,
    mock_trace_dict: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(seconds: float) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr("creditbench.sut.client.asyncio.sleep", _fake_sleep)

    db_err_body = {
        "error": "Invalid `prisma.$queryRawUnsafe()` invocation: Can't reach database server"
    }
    route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(500, json=db_err_body),
            Response(500, json=db_err_body),
            Response(200, json=mock_trace_dict),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        trace = await client.run_pipeline(sample_input)
        assert trace.recommendation == "APPROVE"
        assert route.call_count == 3
        assert sleep_calls == [15.0, 15.0]


@respx.mock
async def test_run_pipeline_wakes_db_after_long_wait(
    test_settings: Settings,
    sample_input: PipelineInput,
    mock_trace_dict: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def _fake_sleep(seconds: float) -> None:
        pass

    monkeypatch.setattr("creditbench.sut.client.asyncio.sleep", _fake_sleep)

    policy_route = respx.get("http://mock-creditsense.test/api/eval/policy").mock(
        return_value=Response(200, json={"chunks": [], "gitSha": "sha-1"})
    )
    run_route = respx.post("http://mock-creditsense.test/api/eval/run").mock(
        side_effect=[
            Response(429, json={"error": "TPD reached. Please try again in 2m20s."}),
            Response(200, json=mock_trace_dict),
        ]
    )
    async with CreditSenseHttpClient(settings=test_settings) as client:
        trace = await client.run_pipeline(sample_input)
        assert trace.recommendation == "APPROVE"
        assert run_route.call_count == 2
        assert policy_route.call_count == 1

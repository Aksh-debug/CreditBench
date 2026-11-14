"""Unit tests for continuous online evaluation and Langfuse integration."""

import pytest
import respx
from httpx import Response
from typer.testing import CliRunner

from creditbench.cli import app
from creditbench.judge.client import MockJudgeClient
from creditbench.online.client import MockLangfuseOnlineClient
from creditbench.online.evaluator import OnlineEvaluator

runner = CliRunner()


@pytest.mark.asyncio
async def test_online_eval_run_and_scoring() -> None:
    client = MockLangfuseOnlineClient()
    judge = MockJudgeClient()

    evaluator = OnlineEvaluator(
        langfuse_client=client,
        judge=judge,
        creditsense_url="http://localhost:3000",
    )

    report = await evaluator.run(sample_size=3, threshold=0.70)

    assert report.sample_size == 3
    assert report.passed is True
    assert report.rolling_triad_average >= 0.70
    assert len(report.trace_scores) == 3

    # Check scores were submitted back to Langfuse mock client
    score_names = {s["name"] for s in client.recorded_scores}
    assert "context_relevance" in score_names
    assert "groundedness" in score_names
    assert "answer_relevance" in score_names
    assert "rag_triad_average" in score_names


@pytest.mark.asyncio
async def test_online_eval_threshold_breach_alert() -> None:
    client = MockLangfuseOnlineClient()
    judge = MockJudgeClient()

    evaluator = OnlineEvaluator(
        langfuse_client=client,
        judge=judge,
        creditsense_url="http://localhost:3000",
    )

    # Threshold set higher than possible score (e.g. 1.5) triggers alert
    report = await evaluator.run(sample_size=2, threshold=1.50)
    assert report.passed is False
    assert "QUALITY DROP" in report.alert_message


@pytest.mark.asyncio
@respx.mock
async def test_fetch_human_agreement_metrics() -> None:
    respx.get("http://localhost:3000/api/eval/decisions").mock(
        return_value=Response(
            200,
            json={
                "totalDecisions": 10,
                "agreedCount": 9,
                "disagreedCount": 1,
                "agreementRate": 0.90,
                "decisions": [
                    {
                        "id": "dec-01",
                        "applicationId": "app-01",
                        "humanOutcome": "APPROVED",
                        "aiRecommendation": "APPROVE",
                        "agreedWithAi": True,
                        "note": "Verified",
                        "createdAt": "2026-11-14T10:00:00Z",
                    }
                ],
            },
        )
    )

    client = MockLangfuseOnlineClient()
    judge = MockJudgeClient()

    evaluator = OnlineEvaluator(
        langfuse_client=client,
        judge=judge,
        creditsense_url="http://localhost:3000",
        eval_api_key="test-eval-key",
    )

    human_metrics = await evaluator.fetch_human_agreement_metrics()
    assert human_metrics is not None
    assert human_metrics.total_decisions == 10
    assert human_metrics.agreed_count == 9
    assert human_metrics.agreement_rate == 0.90


def test_cli_online_eval_command() -> None:
    # 1. Healthy run (exits 0)
    res_pass = runner.invoke(
        app,
        ["online-eval", "--sample-size", "2", "--threshold", "0.60", "--mock"],
    )
    assert res_pass.exit_code == 0
    assert "MOCK DATA — NOT A RESULT" in res_pass.stdout
    assert "Production Online Evaluation Summary" in res_pass.stdout
    assert "HEALTHY" in res_pass.stdout

    # 2. Strict threshold breach (exits 1)
    res_fail = runner.invoke(
        app,
        ["online-eval", "--sample-size", "2", "--threshold", "1.50", "--mock"],
    )
    assert res_fail.exit_code == 1
    assert "MOCK DATA — NOT A RESULT" in res_fail.stdout
    assert "QUALITY ALERT" in res_fail.stdout


@pytest.mark.asyncio
async def test_online_eval_write_scores_false_refuses_to_write() -> None:
    client = MockLangfuseOnlineClient()
    judge = MockJudgeClient()

    evaluator = OnlineEvaluator(
        langfuse_client=client,
        judge=judge,
        creditsense_url="http://localhost:3000",
        write_scores=False,
    )

    report = await evaluator.run(sample_size=3, threshold=0.70)
    assert report.sample_size == 3
    # When write_scores=False, recorded_scores must remain empty
    assert len(client.recorded_scores) == 0

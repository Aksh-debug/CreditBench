"""Unit tests for LLM judge, RAG triad, calibration, and bias probes."""

from pathlib import Path

import pytest
from pydantic import BaseModel

from creditbench.judge.calibration import (
    compute_cohens_kappa,
    evaluate_split_calibration,
    export_annotation_sheet_csv,
    load_annotation_sheet_csv,
    sample_for_human_annotation,
)
from creditbench.judge.client import GeminiJudgeClient, MockJudgeClient
from creditbench.judge.probes import probe_length_bias, probe_order_bias
from creditbench.judge.triad import (
    AnswerRelevanceMetric,
    ContextRelevanceMetric,
    GroundednessMetric,
    RAGTriadEvaluator,
    _AnswerRelevanceOutput,
    _ChunkRelevanceOutput,
    _GroundednessOutput,
)
from creditbench.models import (
    ApplicationData,
    CaseCategory,
    CaseDifficulty,
    ClaimVerification,
    DocumentData,
    DocumentType,
    ExtractedData,
    FindingData,
    FindingSeverity,
    GoldenCase,
    PipelineTrace,
    Recommendation,
    RetrievedChunkData,
    StepLatencies,
)


def _make_sample_trace() -> PipelineTrace:
    return PipelineTrace(
        application=ApplicationData(
            applicant_name="Sunil Rao",
            amount_requested=400_000,
            tenure_months=36,
            purpose="Debt Consolidation",
        ),
        extracted=ExtractedData(
            monthly_income=85_000,
            monthly_obligations=15_000,
            average_bank_balance=90_000,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=760,
        ),
        retrieval_query="unsecured personal loan debt consolidation",
        retrieved_chunks=[
            RetrievedChunkData(
                id="POL-FOIR-001",
                title="FOIR Ceiling Rule",
                content="Max FOIR is 50% for salaried applicants.",
                distance=0.15,
            ),
            RetrievedChunkData(
                id="POL-RATE-001",
                title="Interest Rate Schedule",
                content="Standard personal loan interest rate is 14.5% p.a.",
                distance=0.22,
            ),
        ],
        reasoning=(
            "Applicant has net monthly income of INR 85,000 and obligations of INR 15,000. "
            "Proposed monthly EMI is calculated at INR 13,768. Combined debt service equals "
            "INR 28,768, producing a FOIR of 33.8% which complies with the 50% ceiling."
        ),
        recommendation=Recommendation.APPROVE,
        confidence=92,
        findings=[
            FindingData(
                label="FOIR Assessment",
                severity=FindingSeverity.LOW,
                detail="FOIR 33.8% is below 50% cap",
                policy_ref="FOIR Ceiling Rule",
            )
        ],
        cited_policy_ids=["POL-FOIR-001"],
        model_used="test-model",
        latencies=StepLatencies(
            extraction_ms=100,
            retrieval_ms=50,
            assessment_ms=150,
            total_ms=300,
        ),
        config_fingerprint="test-fp-123",
    )


def test_cohens_kappa_perfect_agreement() -> None:
    human = [1, 1, 0, 0, 1]
    judge = [1, 1, 0, 0, 1]
    kappa, agree, cm = compute_cohens_kappa(human, judge)
    assert kappa == 1.0
    assert agree == 1.0
    assert cm["1"]["1"] == 3
    assert cm["0"]["0"] == 2


def test_cohens_kappa_complete_disagreement() -> None:
    human = [1, 1, 1, 1]
    judge = [0, 0, 0, 0]
    kappa, agree, cm = compute_cohens_kappa(human, judge)
    assert kappa == 0.0
    assert agree == 0.0
    assert cm["1"]["0"] == 4


def test_cohens_kappa_partial_agreement() -> None:
    human = [1, 1, 1, 1, 0, 0, 0, 0]
    judge = [1, 1, 1, 0, 0, 0, 0, 1]  # 6 matches out of 8
    kappa, agree, cm = compute_cohens_kappa(human, judge)
    assert 0.4 <= kappa <= 0.6
    assert agree == 0.75


@pytest.mark.asyncio
async def test_context_relevance_metric() -> None:
    mock_judge = MockJudgeClient()
    mock_judge.set_default(
        _ChunkRelevanceOutput,
        _ChunkRelevanceOutput(
            reasoning="Clause directly governs personal loan FOIR limit.",
            is_relevant=True,
            relevance_score=1.0,
        ),
    )

    metric = ContextRelevanceMetric(mock_judge)
    app = ApplicationData(
        applicant_name="Sunil Rao",
        amount_requested=400_000,
        tenure_months=36,
        purpose="Debt Consolidation",
    )
    chunks = [
        RetrievedChunkData(
            id="POL-FOIR-001",
            title="FOIR Ceiling Rule",
            content="Max FOIR is 50%.",
            distance=0.1,
        )
    ]

    res = await metric.compute((app, chunks))
    assert res.total_chunks == 1
    assert res.relevant_chunks_count == 1
    assert res.average_relevance == 1.0
    assert res.chunk_judgements[0].is_relevant is True


@pytest.mark.asyncio
async def test_groundedness_metric() -> None:
    mock_judge = MockJudgeClient()
    mock_judge.set_default(
        _GroundednessOutput,
        _GroundednessOutput(
            claims=[
                ClaimVerification(
                    claim="Income is INR 85,000",
                    is_supported=True,
                    evidence="Verified in salary slip",
                ),
                ClaimVerification(
                    claim="Applicant has 10 luxury cars",
                    is_supported=False,
                    evidence="Not found in application documents",
                ),
            ]
        ),
    )

    metric = GroundednessMetric(mock_judge)
    trace = _make_sample_trace()
    docs = [
        DocumentData(
            type=DocumentType.PAYSLIP,
            file_name="salary.pdf",
            raw_text="Net pay: INR 85,000",
        )
    ]

    res = await metric.compute((trace, docs))
    assert res.total_claims_count == 2
    assert res.supported_claims_count == 1
    assert res.groundedness_score == 0.5


@pytest.mark.asyncio
async def test_answer_relevance_metric() -> None:
    mock_judge = MockJudgeClient()
    mock_judge.set_default(
        _AnswerRelevanceOutput,
        _AnswerRelevanceOutput(
            reasoning="Directly evaluates repayment capacity and approves loan.",
            is_relevant=True,
            relevance_score=0.95,
        ),
    )

    metric = AnswerRelevanceMetric(mock_judge)
    trace = _make_sample_trace()
    res = await metric.compute(trace)

    assert res.is_relevant is True
    assert res.relevance_score == 0.95


@pytest.mark.asyncio
async def test_rag_triad_evaluator() -> None:
    mock_judge = MockJudgeClient()
    mock_judge.set_default(
        _ChunkRelevanceOutput,
        _ChunkRelevanceOutput(
            reasoning="Relevant clause",
            is_relevant=True,
            relevance_score=1.0,
        ),
    )
    mock_judge.set_default(
        _GroundednessOutput,
        _GroundednessOutput(
            claims=[
                ClaimVerification(
                    claim="Income verified",
                    is_supported=True,
                    evidence="Found",
                )
            ]
        ),
    )
    mock_judge.set_default(
        _AnswerRelevanceOutput,
        _AnswerRelevanceOutput(
            reasoning="Relevant answer",
            is_relevant=True,
            relevance_score=1.0,
        ),
    )

    evaluator = RAGTriadEvaluator(mock_judge)
    trace = _make_sample_trace()
    docs = [
        DocumentData(
            type=DocumentType.PAYSLIP,
            file_name="slip.pdf",
            raw_text="Income 85k",
        )
    ]

    triad = await evaluator.evaluate_trace(trace, docs)
    assert triad.context_relevance.average_relevance == 1.0
    assert triad.groundedness.groundedness_score == 1.0
    assert triad.answer_relevance.relevance_score == 1.0
    assert triad.triad_mean_score == 1.0


@pytest.mark.asyncio
async def test_bias_probes() -> None:
    mock_judge = MockJudgeClient()
    mock_judge.set_default(
        _ChunkRelevanceOutput,
        _ChunkRelevanceOutput(
            reasoning="Clause match",
            is_relevant=True,
            relevance_score=0.9,
        ),
    )
    mock_judge.set_default(
        _AnswerRelevanceOutput,
        _AnswerRelevanceOutput(
            reasoning="Relevant",
            is_relevant=True,
            relevance_score=0.9,
        ),
    )

    evaluator = RAGTriadEvaluator(mock_judge)
    trace = _make_sample_trace()

    # Length bias
    res_len = await probe_length_bias(trace, evaluator)
    assert res_len.probe_name == "length_bias"
    assert res_len.metric_name == "answer_relevance"

    # Order bias
    res_ord = await probe_order_bias(trace, evaluator)
    assert res_ord.probe_name == "order_bias"
    assert res_ord.metric_name == "context_relevance"


def test_calibration_sampling_and_csv(tmp_path: Path) -> None:
    app = ApplicationData(
        applicant_name="Deepak Joshi",
        amount_requested=250_000,
        tenure_months=24,
        purpose="Travel",
    )
    case = GoldenCase(
        case_id="GOLD-001",
        application=app,
        documents=[],
        gold_extracted=ExtractedData(monthly_income=70_000),
        gold_clause_ids=["POL-1"],
        acceptable_recommendations=[Recommendation.APPROVE],
        strictest_recommendation=Recommendation.APPROVE,
        category=CaseCategory.CLEAR_APPROVE,
        difficulty=CaseDifficulty.EASY,
    )
    trace = _make_sample_trace()

    items = sample_for_human_annotation(cases=[case], traces=[trace], sample_size=10)
    assert len(items) > 0
    assert items[0]["item_id"].startswith("ITEM-")

    csv_path = tmp_path / "sheet.csv"
    export_annotation_sheet_csv(items, csv_path)
    assert csv_path.exists()

    loaded = load_annotation_sheet_csv(csv_path)
    assert len(loaded) == len(items)

    # Test calibration split
    for it in loaded:
        it["human_label"] = "1"

    judge_preds = {it["item_id"]: 1 for it in loaded}
    report = evaluate_split_calibration(loaded, judge_preds, dev_ratio=0.5)
    assert len(report.dev_stats) > 0
    assert len(report.heldout_stats) > 0


def test_gemini_judge_client_cache(tmp_path: Path) -> None:
    from creditbench.config import Settings

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
    )
    client = GeminiJudgeClient(settings=settings)

    class DummyModel(BaseModel):
        rating: int

    cache_path = client._get_cache_path("gemini-test", "test prompt", "DummyModel")
    client._write_cache(cache_path, {"rating": 5})

    cached_data = client._read_cache(cache_path)
    assert cached_data is not None
    assert cached_data["rating"] == 5


def test_calibration_fails_without_stored_prediction() -> None:
    """Proves calibration strictly fails with ValueError if an item is missing judge predictions."""
    items = [
        {"item_id": "ITEM-001", "metric": "groundedness", "human_label": "1"},
        {"item_id": "ITEM-002", "metric": "groundedness", "human_label": "0"},
    ]
    incomplete_predictions = {"ITEM-001": 1}  # Missing ITEM-002

    with pytest.raises(ValueError, match="Missing judge prediction for item 'ITEM-002'"):
        evaluate_split_calibration(items, incomplete_predictions, dev_ratio=0.5)


def test_calibration_kappa_computation_with_disagreement() -> None:
    """Proves Cohen's kappa is computed accurately from a fixture where judge and human disagree."""
    # 10 items with 7 agreements and 3 disagreements
    h_labels = [1, 1, 1, 1, 0, 0, 1, 0, 1, 0]
    j_labels = [1, 1, 1, 0, 0, 1, 1, 0, 0, 0]

    kappa, p_agree, cm = compute_cohens_kappa(h_labels, j_labels)
    assert kappa == 0.40
    assert p_agree == 0.70
    assert cm["1"]["1"] == 4
    assert cm["1"]["0"] == 2
    assert cm["0"]["1"] == 1
    assert cm["0"]["0"] == 3

    items = [
        {"item_id": f"ITEM-{i:03d}", "metric": "groundedness", "human_label": str(h)}
        for i, h in enumerate(h_labels, 1)
    ]
    judge_preds = {f"ITEM-{i:03d}": j for i, j in enumerate(j_labels, 1)}

    # Using dev_ratio=1.0 puts all items into dev_stats
    report = evaluate_split_calibration(items, judge_preds, dev_ratio=1.0)
    dev_stat = report.dev_stats["groundedness"]
    assert dev_stat.cohens_kappa == 0.40
    assert dev_stat.percent_agreement == 0.70
    assert dev_stat.sample_size == 10
    assert dev_stat.confusion_matrix == cm


@pytest.mark.asyncio
async def test_gemini_judge_cache_versioning_and_503_retry(tmp_path: Path) -> None:
    import json

    import respx
    from httpx import Response

    from creditbench.config import Settings

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
        judge_api_key="test-key",
        judge_model="gemini-3.8-flash",
    )
    client = GeminiJudgeClient(settings=settings)

    class DummyOut(BaseModel):
        reasoning: str
        is_pass: bool

    p1 = client._get_cache_path("gemini-3.8-flash", "prompt", "DummyOut", "v1")
    p2 = client._get_cache_path("gemini-3.8-flash", "prompt", "DummyOut", "v2")
    p3 = client._get_cache_path("gemini-2.5-flash", "prompt", "DummyOut", "v2")
    assert p1 != p2
    assert p2 != p3

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
    with respx.mock:
        respx.post(url).mock(
            side_effect=[
                Response(503, json={"error": {"code": 503, "status": "UNAVAILABLE"}}),
                Response(
                    200,
                    json={
                        "candidates": [
                            {
                                "content": {
                                    "parts": [
                                        {
                                            "text": json.dumps(
                                                {"reasoning": "ok", "is_pass": True}
                                            )
                                        }
                                    ]
                                }
                            }
                        ]
                    },
                ),
            ]
        )
        # Patch sleep inside tenacity so test is instant
        with pytest.MonkeyPatch.context() as mp:
            async def _no_sleep(_s: float) -> None:
                pass

            mp.setattr("asyncio.sleep", _no_sleep)
            res = await client.evaluate_structured("test prompt", DummyOut)
            assert res.is_pass is True

    cache_path = client._get_cache_path("gemini-3.8-flash", "test prompt", "DummyOut")
    assert cache_path.exists()
    stored = json.loads(cache_path.read_text(encoding="utf-8"))
    assert stored["judge_model"] == "gemini-3.8-flash"


@pytest.mark.asyncio
async def test_batch_judge_parsing_and_random_mixing(tmp_path: Path) -> None:
    """BatchJudgeRunner mixes metrics randomly (seed 42) and parses JSON array responses."""
    import json

    import respx
    from httpx import Response

    from creditbench.config import Settings
    from creditbench.judge.batch import BatchJudgeItem, BatchJudgeRunner

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
        judge_api_key="test-key",
        judge_model="gemini-test-model",
    )
    client = GeminiJudgeClient(settings=settings)
    runner = BatchJudgeRunner(judge=client, batch_size=10, seed=42, prompt_version="v3-batch")

    metrics = ["context_relevance", "groundedness", "answer_relevance"]
    items = [
        BatchJudgeItem(
            item_id=f"ITEM-{i:03d}",
            metric=metrics[i % 3],
            question=f"Question {i}",
            context=f"Context {i}",
            subject=f"Subject {i}",
        )
        for i in range(12)
    ]

    cached, uncached, est = runner.estimate_requests(items)
    assert cached == 0
    assert uncached == 12
    assert est == 2

    seen_prompts: list[str] = []

    def _handler(request: object) -> Response:
        import re

        req_body = json.loads(request.content.decode("utf-8"))  # type: ignore[attr-defined]
        prompt_text = req_body["contents"][0]["parts"][0]["text"]
        seen_prompts.append(prompt_text)
        ids = re.findall(r"--- ITEM (ITEM-\d+) ---", prompt_text)
        verdicts = [
            {"item_id": iid, "is_pass": int(iid.split("-")[1]) % 2 == 0, "reasoning": f"ok {iid}"}
            for iid in ids
        ]
        return Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": json.dumps(verdicts)}]}}]},
        )

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent"
    with respx.mock:
        respx.post(url).mock(side_effect=_handler)
        results = await runner.evaluate_items(items)

    assert len(results) == 12
    assert len(seen_prompts) == 2
    # Verify metrics are mixed in first batch (not all the same metric)
    first_batch_metrics = set()
    for line in seen_prompts[0].splitlines():
        if line.startswith("Metric: "):
            first_batch_metrics.add(line.split("Metric: ", 1)[1])
    assert len(first_batch_metrics) == 3
    assert results["ITEM-000"].is_pass is True
    assert results["ITEM-001"].is_pass is False


@pytest.mark.asyncio
async def test_batch_judge_missing_id_retry_and_single_fallback(tmp_path: Path) -> None:
    """If a batch has missing/duplicated/extra IDs, retry once then single-item fallback."""
    import json

    import respx
    from httpx import Response

    from creditbench.config import Settings
    from creditbench.judge.batch import BatchJudgeItem, BatchJudgeRunner

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
        judge_api_key="test-key",
        judge_model="gemini-test-model",
    )
    client = GeminiJudgeClient(settings=settings)
    runner = BatchJudgeRunner(judge=client, batch_size=3, seed=42, prompt_version="v3-batch")

    items = [
        BatchJudgeItem(
            item_id=f"ITEM-{i:03d}",
            metric="groundedness",
            question="Q",
            context="C",
            subject=f"S{i}",
        )
        for i in range(3)
    ]

    # Call 1 (batch of 3): returns ITEM-000, ITEM-001, plus EXTRA-999 (missing ITEM-002)
    # Call 2 (retry batch for remaining ITEM-002): returns wrong ID (still missing ITEM-002)
    # Call 3 (single-item fallback for ITEM-002): returns valid single-item verdict
    batch1 = [
        {"item_id": "ITEM-000", "is_pass": True, "reasoning": "r0"},
        {"item_id": "ITEM-001", "is_pass": False, "reasoning": "r1"},
        {"item_id": "EXTRA-999", "is_pass": True, "reasoning": "bad"},
    ]
    batch2 = [{"item_id": "WRONG-ID", "is_pass": True, "reasoning": "bad"}]
    responses = [
        Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": json.dumps(batch1)}]}}]},
        ),
        Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": json.dumps(batch2)}]}}]},
        ),
        Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": json.dumps(
                                        {"is_pass": True, "reasoning": "single fallback ok"}
                                    )
                                }
                            ]
                        }
                    }
                ]
            },
        ),
    ]

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent"
    with respx.mock:
        route = respx.post(url).mock(side_effect=responses)
        results = await runner.evaluate_items(items)
        assert route.call_count == 3

    assert results["ITEM-000"].is_pass is True
    assert results["ITEM-001"].is_pass is False
    assert results["ITEM-002"].is_pass is True
    assert results["ITEM-002"].reasoning == "single fallback ok"


@pytest.mark.asyncio
async def test_batch_judge_per_item_cache_reuse(tmp_path: Path) -> None:
    """Cached items are never re-sent even when a later item fails."""
    import json

    import respx
    from httpx import Response

    from creditbench.config import Settings
    from creditbench.exceptions import SUTDailyLimitError
    from creditbench.judge.batch import BatchJudgeItem, BatchJudgeRunner

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
        judge_api_key="test-key",
        judge_model="gemini-test-model",
    )
    client = GeminiJudgeClient(settings=settings)
    runner = BatchJudgeRunner(judge=client, batch_size=2, seed=42, prompt_version="v3-batch")

    items = [
        BatchJudgeItem(
            item_id=f"ITEM-{i:03d}",
            metric="context_relevance",
            question="Q",
            context="C",
            subject=f"S{i}",
        )
        for i in range(4)
    ]

    def _first_run_ok_then_quota(request: object) -> Response:
        import re

        req_body = json.loads(request.content.decode("utf-8"))  # type: ignore[attr-defined]
        prompt_text = req_body["contents"][0]["parts"][0]["text"]
        ids = re.findall(r"--- ITEM (ITEM-\d+) ---", prompt_text)
        if (
            ("ITEM-000" in ids or "ITEM-001" in ids)
            and len(ids) == 2
            and set(ids) <= {"ITEM-000", "ITEM-001", "ITEM-002", "ITEM-003"}
            and not hasattr(_first_run_ok_then_quota, "done_once")
        ):
            _first_run_ok_then_quota.done_once = True  # type: ignore[attr-defined]
            verdicts = [
                {"item_id": iid, "is_pass": True, "reasoning": "cached"} for iid in ids
            ]
            return Response(
                200,
                json={"candidates": [{"content": {"parts": [{"text": json.dumps(verdicts)}]}}]},
            )
        return Response(
            429,
            json={"error": {"code": 429, "message": "Quota exceeded: requests per day limit"}},
        )

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent"
    with respx.mock:
        respx.post(url).mock(side_effect=_first_run_ok_then_quota)
        with pytest.raises(SUTDailyLimitError):
            await runner.evaluate_items(items)

    # Now 2 items should be cached, only 2 uncached -> 1 estimated request!
    cached, uncached, est = runner.estimate_requests(items)
    assert cached == 2
    assert uncached == 2
    assert est == 1


@pytest.mark.asyncio
async def test_gemini_daily_quota_429_does_not_retry(tmp_path: Path) -> None:
    """A 429 with 'per day' raises SUTDailyLimitError immediately without retrying."""
    import respx
    from httpx import Response

    from creditbench.config import Settings
    from creditbench.exceptions import SUTDailyLimitError
    from creditbench.judge.batch import SingleItemVerdict

    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=False,
        judge_api_key="test-key",
        judge_model="gemini-test-model",
    )
    client = GeminiJudgeClient(settings=settings)
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent"
    with respx.mock:
        msg = "GenerateRequestsPerDayPerProjectPerModel-FreeTier: per day limit exceeded"
        route = respx.post(url).mock(
            return_value=Response(
                429,
                json={"error": {"code": 429, "message": msg}},
            )
        )
        with pytest.raises(SUTDailyLimitError) as exc_info:
            await client.evaluate_structured("test prompt", SingleItemVerdict)
        assert route.call_count == 1
        assert exc_info.value.provider == "Gemini"


def test_cli_judge_predict_daily_quota_exits_75(tmp_path: Path) -> None:
    """CLI judge predict stops cleanly with exit code 75 on daily-quota 429."""
    from unittest.mock import patch

    import respx
    from httpx import Response
    from typer.testing import CliRunner

    from creditbench.cli import app
    from creditbench.config import Settings

    sheet = tmp_path / "sheet.csv"
    sheet.write_text(
        "item_id,metric,question,context,subject,label_guide\n"
        "ITEM-001,groundedness,Q,C,S,1=yes\n",
        encoding="utf-8",
    )
    out = tmp_path / "preds.json"
    settings = Settings(
        judge_cache_dir=tmp_path / "judge_cache",
        judge_cache_enabled=True,
        judge_api_key="test-key",
        judge_model="gemini-test-model",
    )
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent"
    cli_runner = CliRunner()
    with (
        patch("creditbench.cli.get_settings", return_value=settings),
        patch("creditbench.cli.subprocess.run"),
        respx.mock,
    ):
        respx.post(url).mock(
            return_value=Response(
                429,
                json={"error": {"code": 429, "message": "Requests per day exceeded"}},
            )
        )
        res = cli_runner.invoke(
            app,
            ["judge", "predict", "--sheet", str(sheet), "--output", str(out)],
        )
    assert res.exit_code == 75
    assert "GEMINI DAILY LIMIT REACHED — RUN PAUSED" in res.output
    assert "Estimated judge requests: 1" in res.output


def test_split_reasoning_claims_preserves_decimals_and_drops_procedural() -> None:
    """Claim splitter keeps decimal numbers intact and removes procedural meta lines."""
    from creditbench.judge.calibration import split_reasoning_claims

    reasoning = (
        "We need to assess.\n"
        "Steps:\n"
        "- Calculated FOIR is 49.08% with proposed EMI≈440,000*0.012 per month.\n"
        "Monthly income is Rs. 85,000.00 which satisfies POL-EMP-003. "
        "We'll produce recommendation APPROVE with confidence 90.\n"
        "Now call function."
    )
    claims = split_reasoning_claims(reasoning)
    assert any("49.08%" in c and "0.012" in c for c in claims)
    assert any("85,000.00" in c for c in claims)
    joined_lower = " | ".join(claims).lower()
    assert "we need to assess" not in joined_lower
    assert "now call function" not in joined_lower
    assert "we'll produce recommendation" not in joined_lower
    assert "steps:" not in joined_lower


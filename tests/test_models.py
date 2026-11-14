"""Tests for domain models and serialization."""

from creditbench.models import (
    ApplicationData,
    DocumentData,
    DocumentType,
    FindingSeverity,
    PipelineInput,
    PipelineTrace,
    Recommendation,
)


def test_application_data_camel_case() -> None:
    data = {
        "applicantName": "Rahul Verma",
        "amountRequested": 400000,
        "tenureMonths": 24,
        "purpose": "Education",
    }
    app = ApplicationData.model_validate(data)
    assert app.applicant_name == "Rahul Verma"
    assert app.amount_requested == 400000
    assert app.tenure_months == 24
    assert app.purpose == "Education"

    dumped = app.model_dump(by_alias=True)
    assert dumped["applicantName"] == "Rahul Verma"


def test_document_data_validation() -> None:
    doc = DocumentData(
        type=DocumentType.PAYSLIP,
        file_name="payslip.pdf",
        raw_text="Income: 50000",
    )
    assert doc.type == DocumentType.PAYSLIP
    assert doc.file_name == "payslip.pdf"


def test_pipeline_trace_validation() -> None:
    raw_trace = {
        "application": {
            "applicantName": "Priya Nair",
            "amountRequested": 500000,
            "tenureMonths": 36,
            "purpose": "Personal",
        },
        "extracted": {
            "monthlyIncome": 80000,
            "monthlyObligations": 15000,
            "averageBankBalance": 120000,
            "bouncedPayments": 0,
            "employmentType": "SALARIED",
            "creditScore": 750,
            "notes": "Good profile",
        },
        "retrievalQuery": "Personal loan of 500000 over 36 months",
        "retrievedChunks": [
            {
                "id": "c1",
                "title": "FOIR ceiling",
                "content": "Max 50%",
                "distance": 0.15,
            }
        ],
        "reasoning": "Applicant FOIR is within acceptable limits.",
        "recommendation": "APPROVE",
        "confidence": 90,
        "findings": [
            {
                "label": "FOIR within limits",
                "severity": "low",
                "detail": "Under 50%",
                "policyRef": "FOIR ceiling",
            }
        ],
        "citedPolicyIds": ["c1"],
        "modelUsed": "llama-3.3-70b-versatile",
        "latencies": {
            "extractionMs": 400,
            "retrievalMs": 150,
            "assessmentMs": 900,
            "totalMs": 1450,
        },
        "tokenUsage": {
            "promptTokens": 100,
            "completionTokens": 50,
            "totalTokens": 150,
        },
        "configFingerprint": "abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789",
    }

    trace = PipelineTrace.model_validate(raw_trace)
    assert trace.application.applicant_name == "Priya Nair"
    assert trace.recommendation == Recommendation.APPROVE
    assert trace.confidence == 90
    assert len(trace.retrieved_chunks) == 1
    assert trace.retrieved_chunks[0].title == "FOIR ceiling"
    assert trace.findings[0].severity == FindingSeverity.LOW
    assert trace.latencies.total_ms == 1450
    assert trace.token_usage is not None
    assert trace.token_usage.total_tokens == 150


def test_pipeline_input_serialization() -> None:
    app = ApplicationData(
        applicant_name="Test",
        amount_requested=100000,
        tenure_months=12,
        purpose="General",
    )
    pi = PipelineInput(application=app)
    dumped = pi.model_dump(by_alias=True, exclude_none=True)
    assert "application" in dumped
    assert dumped["application"]["applicantName"] == "Test"
    assert dumped["documents"] == []

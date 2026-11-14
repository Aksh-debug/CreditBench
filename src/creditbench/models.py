"""Domain models for CreditBench using Pydantic v2."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base model that automatically maps between camelCase and snake_case."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class DocumentType(StrEnum):
    """Supported document types accepted by CreditSense."""

    BANK_STATEMENT = "BANK_STATEMENT"
    PAYSLIP = "PAYSLIP"
    KYC_ID = "KYC_ID"
    ITR = "ITR"
    OTHER = "OTHER"


class Recommendation(StrEnum):
    """Underwriting recommendations emitted by CreditSense."""

    APPROVE = "APPROVE"
    REVIEW = "REVIEW"
    DECLINE = "DECLINE"


class FindingSeverity(StrEnum):
    """Severity ratings for underwriting findings."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ApplicationData(CamelModel):
    """Loan application details."""

    applicant_name: str = Field(..., description="Name of the applicant")
    amount_requested: int = Field(..., description="Requested loan amount in INR")
    tenure_months: int = Field(..., description="Requested tenure in months")
    purpose: str = Field(..., description="Stated purpose of the loan")


class DocumentData(CamelModel):
    """An applicant document payload."""

    type: DocumentType = Field(..., description="Classification of the document")
    file_name: str = Field(..., description="Filename identifier")
    raw_text: str = Field(..., description="Extracted plain-text content")


class ExtractedData(CamelModel):
    """Structured financial fields extracted from applicant documents."""

    monthly_income: int | None = Field(default=None, description="Net monthly income in INR")
    monthly_obligations: int | None = Field(
        default=None, description="Existing monthly debt obligations in INR"
    )
    average_bank_balance: int | None = Field(
        default=None, description="Average monthly bank balance in INR"
    )
    bounced_payments: int | None = Field(
        default=None, description="Count of failed debits or cheque bounces"
    )
    employment_type: str | None = Field(default=None, description="Employment category")
    credit_score: int | None = Field(default=None, description="Bureau score (e.g. CIBIL)")
    notes: str = Field(default="", description="Narrative observations from extraction")


class RetrievedChunkData(CamelModel):
    """A policy chunk retrieved by vector similarity."""

    id: str = Field(..., description="Unique ID of the policy chunk")
    title: str = Field(..., description="Section title of the credit policy rule")
    content: str = Field(..., description="Full text content of the policy rule")
    distance: float = Field(..., description="Cosine distance from pgvector (<=>)")


class PolicyChunkSummary(CamelModel):
    """Lightweight policy chunk reference returned by /api/eval/policy."""

    id: str = Field(..., description="Unique ID of the policy chunk")
    title: str = Field(..., description="Title of the credit policy chunk")


class FindingData(CamelModel):
    """An individual finding identified during risk assessment."""

    label: str = Field(..., description="Short finding summary")
    severity: FindingSeverity = Field(..., description="Severity level")
    detail: str = Field(..., description="Supporting reasoning detail")
    policy_ref: str | None = Field(default=None, description="Policy title cited by this finding")


class StepLatencies(CamelModel):
    """Latency in milliseconds for each pipeline phase."""

    extraction_ms: int = Field(..., description="Duration of document extraction")
    retrieval_ms: int = Field(..., description="Duration of RAG policy retrieval")
    assessment_ms: int = Field(..., description="Duration of risk assessment")
    total_ms: int = Field(..., description="Total wall-clock duration of pipeline run")


class TokenUsage(CamelModel):
    """LLM token counts reported by API providers."""

    prompt_tokens: int = Field(default=0)
    completion_tokens: int = Field(default=0)
    total_tokens: int = Field(default=0)


class PipelineInput(CamelModel):
    """Input payload submitted to CreditSense pipeline evaluation."""

    application: ApplicationData
    documents: list[DocumentData] = Field(default_factory=list)
    profile_override: ExtractedData | None = Field(
        default=None,
        description="Optional ground-truth profile to isolate assessment testing",
    )


class PipelineTrace(CamelModel):
    """Full execution trace of a loan evaluation pipeline run."""

    application: ApplicationData
    extracted: ExtractedData
    retrieval_query: str
    retrieved_chunks: list[RetrievedChunkData]
    reasoning: str
    recommendation: Recommendation
    confidence: int
    findings: list[FindingData]
    cited_policy_ids: list[str]
    model_used: str
    latencies: StepLatencies
    token_usage: TokenUsage | None = None
    config_fingerprint: str


class RunMetadata(CamelModel):
    """Reproducibility metadata attached to each stored evaluation run."""

    run_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    creditsense_git_sha: str = "unknown"
    creditbench_git_sha: str = "unknown"
    config_fingerprint: str = "unknown"
    random_seed: int = 42
    total_cases: int = 0
    passed_cases: int = 0
    failed_cases: int = 0
    errored_cases: int = 0


class CaseCategory(StrEnum):
    """Stratification categories for benchmark cases."""

    CLEAR_APPROVE = "clear_approve"
    CLEAR_DECLINE = "clear_decline"
    REVIEW = "review"
    BOUNDARY = "boundary"
    MISSING_DATA = "missing_data"
    CONFLICTING_DOCUMENTS = "conflicting_documents"


class CaseDifficulty(StrEnum):
    """Evaluation case difficulty rating."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class OracleResult(CamelModel):
    """Deterministic policy assessment evaluation outcome."""

    proposed_emi: int
    foir: float | None
    triggered_clause_ids: list[str]
    recommendation: Recommendation
    acceptable_recommendations: list[Recommendation]
    strictest_recommendation: Recommendation
    rationale: list[str] = Field(default_factory=list)


class GoldenCase(CamelModel):
    """Ground-truth evaluation benchmark case."""

    case_id: str = Field(..., description="Unique case identifier (e.g. GOLD-001)")
    application: ApplicationData
    documents: list[DocumentData] = Field(default_factory=list)
    gold_extracted: ExtractedData
    gold_clause_ids: list[str] = Field(
        default_factory=list, description="Ground truth policy clauses applicable to this case"
    )
    acceptable_recommendations: list[Recommendation] = Field(
        ..., description="Set of permissible advisory recommendations"
    )
    strictest_recommendation: Recommendation = Field(
        ..., description="The strictest valid underwriting outcome"
    )
    category: CaseCategory = Field(..., description="Stratum category")
    difficulty: CaseDifficulty = Field(..., description="Difficulty rating")
    notes: str = Field(default="", description="Human audit or edge-case context")


class RunRecord(CamelModel):
    """A complete persisted benchmark run."""

    metadata: RunMetadata
    traces: list[PipelineTrace] = Field(default_factory=list)
    errors: list[dict[str, Any]] = Field(default_factory=list)

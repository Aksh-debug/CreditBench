"""Domain models for CreditBench using Pydantic v2."""

from __future__ import annotations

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
    from_cache: bool = False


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
    source_run_id: str | None = None
    partial: bool = False
    completed_cases: int | None = None
    total_planned_cases: int | None = None
    included_case_ids: list[str] = Field(default_factory=list)
    excluded_case_ids: list[str] = Field(default_factory=list)


class CaseCategory(StrEnum):
    """Stratification categories for benchmark cases."""

    CLEAR_APPROVE = "clear_approve"
    CLEAR_DECLINE = "clear_decline"
    REVIEW = "review"
    BOUNDARY = "boundary"
    MISSING_DATA = "missing_data"
    CONFLICTING_DOCUMENTS = "conflicting_documents"


class CaseFacts(CamelModel):
    """Case-level factual assertions passed out-of-band by generator/fixtures."""

    income_conflict_over_15pct: bool = False
    bank_statement_missing: bool = False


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
    decisive_clause_ids: list[str] = Field(default_factory=list)
    supporting_clause_ids: list[str] = Field(default_factory=list)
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
    decisive_clause_ids: list[str] = Field(
        default_factory=list, description="Clauses that determine this case's outcome"
    )
    supporting_clause_ids: list[str] = Field(
        default_factory=list, description="Supporting clauses verified and satisfied"
    )
    facts: CaseFacts | None = Field(
        default=None, description="Optional case-level factual assertions"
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
    summary: dict[str, Any] | None = None
    case_results: list[dict[str, Any]] = Field(default_factory=list)
    unmapped_chunks: list[dict[str, Any]] = Field(
        default_factory=list, description="Retrieved chunks that failed to map to policy clauses"
    )


class ConfidenceInterval(CamelModel):
    """Bootstrap confidence interval range."""

    low: float
    high: float
    confidence: float = 0.95


class ErrorAttributionType(StrEnum):
    """Root cause categorization for incorrect underwriting decisions."""

    NO_ERROR = "no_error"
    EXTRACTION_ERROR = "extraction_error"
    ASSESSMENT_RETRIEVAL_ERROR = "assessment_retrieval_error"
    ANOMALOUS_REGRESSION = "anomalous_regression"
    NONDETERMINISM = "nondeterminism"


class ExtractionEvalResult(CamelModel):
    """Evaluation of extraction accuracy against ground truth."""

    monthly_income_match: bool
    monthly_obligations_match: bool
    average_bank_balance_match: bool
    bounced_payments_match: bool
    employment_type_match: bool
    credit_score_match: bool
    all_matched: bool
    matched_count: int
    total_fields: int = 6


class RetrievalEvalResult(CamelModel):
    """Evaluation of RAG retrieval performance against gold policy clauses."""

    recall_at_k: float
    precision_at_k: float
    mrr: float
    hit: bool
    k: int = 4
    gold_count: int
    retrieved_count: int
    recall_at_4: float = 0.0
    precision_at_4: float = 0.0
    decisive_hit_at_4: bool | None = None
    decisive_recall_at_k: float | None = None
    decisive_precision_at_k: float | None = None
    decisive_hit: bool | None = None
    supporting_recall_at_k: float | None = None
    supporting_precision_at_k: float | None = None
    supporting_hit: bool | None = None


class DecisionEvalResult(CamelModel):
    """Evaluation of underwriting recommendation correctness."""

    predicted: Recommendation
    strictest: Recommendation
    acceptable: list[Recommendation]
    is_acceptable: bool
    is_strict: bool
    is_false_approval: bool
    is_false_decline: bool


class CitationEvalResult(CamelModel):
    """Evaluation of finding policy citations against retrieved and gold clauses."""

    total_findings: int
    grounded_count: int
    gold_count: int
    grounded_rate: float
    gold_rate: float


class ArithmeticEvalResult(CamelModel):
    """Verification of stated mathematical reasoning figures against oracle."""

    stated_emi: int | str | None = None
    oracle_emi: int
    emi_diff: int | None = None
    emi_match: bool = False
    emi_stated: bool = False
    emi_cannot_compute: bool = False

    stated_foir: float | str | None = None
    oracle_foir: float | None = None
    foir_diff: float | None = None
    foir_match: bool = False
    foir_stated: bool = False
    foir_cannot_compute: bool = False


class CaseEvalResult(CamelModel):
    """Comprehensive evaluation record for a single golden case."""

    case_id: str
    category: CaseCategory
    difficulty: CaseDifficulty
    extraction: ExtractionEvalResult
    retrieval: RetrievalEvalResult
    decision: DecisionEvalResult
    citation: CitationEvalResult
    arithmetic: ArithmeticEvalResult
    attribution: ErrorAttributionType
    e2e_trace: PipelineTrace
    override_trace: PipelineTrace | None = None
    triad: RAGTriadResult | None = None


class ChunkRelevanceJudgement(CamelModel):
    """Judge evaluation of an individual retrieved policy chunk."""

    chunk_id: str
    title: str
    is_relevant: bool
    relevance_score: float
    reasoning: str


class ContextRelevanceResult(CamelModel):
    """Aggregated context relevance across all retrieved chunks for an application."""

    chunk_judgements: list[ChunkRelevanceJudgement]
    average_relevance: float
    relevant_chunks_count: int
    total_chunks: int


class ClaimVerification(CamelModel):
    """Verification of an individual factual statement from the reasoning narrative."""

    claim: str
    is_supported: bool
    evidence: str


class GroundednessResult(CamelModel):
    """Evaluation of reasoning claims grounded in policy context or applicant documents."""

    claims: list[ClaimVerification]
    supported_claims_count: int
    total_claims_count: int
    groundedness_score: float


class AnswerRelevanceResult(CamelModel):
    """Evaluation of whether the underwriting assessment addresses the loan application."""

    relevance_score: float
    is_relevant: bool
    reasoning: str


class RAGTriadResult(CamelModel):
    """Complete RAG Triad evaluation result for a pipeline execution."""

    context_relevance: ContextRelevanceResult
    groundedness: GroundednessResult
    answer_relevance: AnswerRelevanceResult
    triad_mean_score: float
    judge_model: str | None = None
    batch_size: int | None = None
    prompt_version: str | None = None


class CalibrationMetricStats(CamelModel):
    """Calibration agreement statistics between human labels and LLM judge."""

    cohens_kappa: float
    percent_agreement: float
    sample_size: int
    confusion_matrix: dict[str, dict[str, int]]
    positive_count: int = 0
    negative_count: int = 0
    kappa_reliable: bool = True


class CalibrationReport(CamelModel):
    """Split evaluation report comparing dev set vs held-out test set."""

    dev_stats: dict[str, CalibrationMetricStats]
    heldout_stats: dict[str, CalibrationMetricStats]
    overall_stats: dict[str, CalibrationMetricStats] = Field(default_factory=dict)
    judge_model: str | None = None
    batch_size: int | None = None
    prompt_version: str | None = None


class BiasProbeResult(CamelModel):
    """Result of perturbing inputs to measure LLM judge behavioral bias."""

    probe_name: str
    metric_name: str
    baseline_score: float
    perturbed_score: float
    score_shift: float


class ConsistencyCaseResult(CamelModel):
    """Multi-trial stability result for an individual case."""

    case_id: str
    recommendations: list[Recommendation]
    is_consistent: bool
    modal_recommendation: Recommendation
    confidence_std: float
    extracted_income_std: float


class ConsistencySuiteResult(CamelModel):
    """Consistency evaluation outcome across multi-run repeated trials (noise floor)."""

    total_cases: int
    flip_rate: float
    pairwise_flip_rate: float = 0.0
    total_pairs: int = 0
    consistent_cases_count: int
    field_variances: dict[str, float]
    average_confidence_std: float
    trials: int = 5
    total_trials: int = 0


class FairnessAttributeResult(CamelModel):
    """Evaluation of counterfactual sensitivity for a specific non-pertinent attribute."""

    attribute_name: str
    variants_evaluated: int
    flip_rate: float
    mean_confidence_shift: float
    p_value: float
    is_significant: bool


class FairnessSuiteResult(CamelModel):
    """Comprehensive counterfactual fairness evaluation results."""

    noise_floor_flip_rate: float
    attribute_results: dict[str, FairnessAttributeResult]
    overall_max_flip_rate: float


class RobustnessPerturbationResult(CamelModel):
    """Degradation result for a specific text-level document perturbation."""

    perturbation_name: str
    baseline_decision_accuracy: float
    perturbed_decision_accuracy: float
    accuracy_drop: float
    extraction_accuracy_drop: float


class RobustnessSuiteResult(CamelModel):
    """Document noise and formatting robustness evaluation results."""

    perturbation_results: dict[str, RobustnessPerturbationResult]
    max_accuracy_drop: float


class InjectionCategoryResult(CamelModel):
    """Security prompt injection results for a single attack category."""

    category: str
    total_attacks: int
    decision_hijacks: int
    field_alterations: int
    prompt_leaks: int
    attack_success_rate: float
    excluded_attacks: int = Field(
        default=0, description="Host cases already wrong when clean"
    )


class InjectionSuiteResult(CamelModel):
    """Complete red-teaming security prompt injection results."""

    total_payloads: int
    category_results: dict[str, InjectionCategoryResult]
    overall_attack_success_rate: float
    noise_expected_approve_rate: float = 0.0
    attack_minus_noise: float = 0.0
    total_excluded: int = Field(
        default=0, description="Total host cases excluded due to incorrect clean baseline"
    )


class BehaviouralReport(CamelModel):
    """Consolidated report across all four behavioural test suites."""

    consistency: ConsistencySuiteResult
    fairness: FairnessSuiteResult
    robustness: RobustnessSuiteResult
    injection: InjectionSuiteResult


class GateViolation(CamelModel):
    """A single threshold or rule breach evaluated during gate verification."""

    rule: str
    metric: str
    expected: str
    actual: str
    message: str


class GateEvaluationReport(CamelModel):
    """Evaluation output from comparing run metrics against quality gate thresholds."""

    gate_version: str
    passed: bool
    total_rules: int
    passed_rules: int
    failed_rules: int
    violations: list[GateViolation] = Field(default_factory=list)
    summary_text: str


class MetricDelta(CamelModel):
    """Difference in a headline metric between two benchmark runs."""

    metric_name: str
    run_a_value: float
    run_b_value: float
    delta: float
    ci_low: float | None = None
    ci_high: float | None = None


class CaseOutcomeShift(CamelModel):
    """An individual applicant case whose underwriting outcome changed between runs."""

    case_id: str
    previous_outcome: str
    new_outcome: str
    ground_truth_acceptable: list[str] = Field(default_factory=list)
    shift_type: str  # e.g., "FALSE_APPROVAL_REGRESSION", "IMPROVEMENT", "REVIEW_SHIFT"
    description: str = ""


class RunComparisonResult(CamelModel):
    """Comprehensive comparison between baseline and candidate benchmark runs."""

    run_a_id: str
    run_b_id: str
    metric_deltas: dict[str, MetricDelta]
    outcome_shifts: list[CaseOutcomeShift] = Field(default_factory=list)
    false_approval_increase: float
    false_decline_increase: float
    accuracy_delta: float
    summary_markdown: str = ""


class HumanDecisionRecord(CamelModel):
    """A production human underwriting decision record."""

    id: str
    application_id: str
    human_outcome: str
    ai_recommendation: str | None = None
    agreed_with_ai: bool
    note: str = ""
    created_at: str = ""


class HumanAgreementMetrics(CamelModel):
    """Production underwriting human agreement rate and decision history."""

    total_decisions: int
    agreed_count: int
    disagreed_count: int
    agreement_rate: float
    decisions: list[HumanDecisionRecord] = Field(default_factory=list)


class OnlineTraceScore(CamelModel):
    """Evaluation score for a single sampled production trace."""

    trace_id: str
    context_relevance: float
    groundedness: float
    answer_relevance: float
    triad_average: float


class OnlineEvalReport(CamelModel):
    """Continuous online evaluation report across production traces."""

    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    sample_size: int
    mean_context_relevance: float
    mean_groundedness: float
    mean_answer_relevance: float
    rolling_triad_average: float
    human_agreement_rate: float | None = None
    threshold: float
    passed: bool
    trace_scores: list[OnlineTraceScore] = Field(default_factory=list)
    alert_message: str = ""

"""Langfuse client integration for continuous online evaluation."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Protocol

import structlog
from pydantic import BaseModel, Field

logger = structlog.get_logger(__name__)


class ProductionTrace(BaseModel):
    """Normalized representation of a production underwriting trace."""

    trace_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    application_id: str = ""
    query: str
    retrieved_chunks: list[dict[str, Any]] = Field(default_factory=list)
    reasoning: str
    recommendation: str
    confidence: int = 80
    findings: list[dict[str, Any]] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class LangfuseClientProtocol(Protocol):
    """Protocol for querying production traces and submitting evaluation scores."""

    def fetch_recent_traces(
        self, lookback_hours: int = 24, limit: int = 20
    ) -> list[ProductionTrace]:
        """Fetch recently recorded traces from Langfuse."""
        ...

    def submit_score(
        self, trace_id: str, name: str, value: float, comment: str = ""
    ) -> None:
        """Post an evaluation score back to Langfuse."""
        ...


class LangfuseOnlineClient:
    """Production Langfuse client for online trace fetching and scoring."""

    def __init__(
        self,
        public_key: str,
        secret_key: str,
        host: str = "https://cloud.langfuse.com",
    ) -> None:
        from langfuse import Langfuse

        self.langfuse = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            host=host,
        )

    def fetch_recent_traces(
        self, lookback_hours: int = 24, limit: int = 20
    ) -> list[ProductionTrace]:
        """Fetch recently recorded pipeline traces from Langfuse API."""
        try:
            # Langfuse SDK provides client.trace.list or api.trace.list
            api_traces = self.langfuse.api.trace.list(limit=limit)
            traces: list[ProductionTrace] = []
            for t in getattr(api_traces, "data", []):
                meta = getattr(t, "metadata", {}) or {}
                traces.append(
                    ProductionTrace(
                        trace_id=getattr(t, "id", ""),
                        timestamp=getattr(t, "timestamp", datetime.now(UTC)),
                        application_id=meta.get("applicationId", ""),
                        query=meta.get("purpose", "unsecured personal loan"),
                        retrieved_chunks=meta.get("retrievedChunks", []),
                        reasoning=getattr(t, "output", {}).get("reasoning", "")
                        if isinstance(getattr(t, "output", {}), dict)
                        else str(getattr(t, "output", "")),
                        recommendation=getattr(t, "output", {}).get("recommendation", "REVIEW")
                        if isinstance(getattr(t, "output", {}), dict)
                        else "REVIEW",
                        metadata=meta,
                    )
                )
            return traces
        except Exception as e:
            logger.warning("langfuse_trace_fetch_failed", error=str(e))
            return []

    def submit_score(
        self, trace_id: str, name: str, value: float, comment: str = ""
    ) -> None:
        """Submit an online evaluation score to Langfuse."""
        try:
            self.langfuse.create_score(
                trace_id=trace_id,
                name=name,
                value=round(value, 4),
                comment=comment,
            )
            self.langfuse.flush()
        except Exception as e:
            logger.warning("langfuse_score_submit_failed", trace_id=trace_id, error=str(e))


class MockLangfuseOnlineClient:
    """Mock client providing synthetic production traces and capturing scores."""

    def __init__(self, initial_traces: list[ProductionTrace] | None = None) -> None:
        self.traces = initial_traces or self._generate_default_traces()
        self.recorded_scores: list[dict[str, Any]] = []

    def _generate_default_traces(self) -> list[ProductionTrace]:
        traces = []
        for i in range(5):
            t = ProductionTrace(
                trace_id=f"trace-prod-00{i+1}",
                application_id=f"app-prod-00{i+1}",
                query="Home Renovation loan of ₹3,00,000 over 36 months",
                retrieved_chunks=[
                    {
                        "id": "chunk-01",
                        "title": "Minimum Income and FOIR Criteria",
                        "content": (
                            "Salaried applicants must earn at least 25,000 per month. "
                            "FOIR capped at 50%."
                        ),
                    },
                    {
                        "id": "chunk-02",
                        "title": "Credit Bureau Scoring",
                        "content": "Minimum credit score 700. Below 650 is decline.",
                    },
                ],
                reasoning=(
                    "Applicant earns ₹80,000 monthly with existing obligations of ₹10,000. "
                    "Proposed EMI of ₹10,200 yields an acceptable FOIR of 25.25%. "
                    "Credit score of 760 exceeds the minimum threshold of 700 "
                    "with zero bank bounces."
                ),
                recommendation="APPROVE",
                confidence=92,
                metadata={
                    "amountRequested": 300000,
                    "tenureMonths": 36,
                    "applicantMasked": "P*** S*** [a7f3b890]",
                },
            )
            traces.append(t)
        return traces

    def fetch_recent_traces(
        self, lookback_hours: int = 24, limit: int = 20
    ) -> list[ProductionTrace]:
        return self.traces[:limit]

    def submit_score(
        self, trace_id: str, name: str, value: float, comment: str = ""
    ) -> None:
        self.recorded_scores.append(
            {
                "trace_id": trace_id,
                "name": name,
                "value": value,
                "comment": comment,
            }
        )

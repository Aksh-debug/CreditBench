"""Protocol definition for LLM-as-a-judge clients."""

from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class JudgeClient(Protocol):
    """Protocol for structured output LLM evaluation judges."""

    async def evaluate_structured(
        self,
        prompt: str,
        response_model: type[T],
        temperature: float = 0.0,
    ) -> T:
        """Execute a judge prompt and parse structured output into a Pydantic model."""
        ...

    async def evaluate_structured_array(
        self,
        prompt: str,
        item_schema: dict[str, Any],
        item_model: type[T],
        temperature: float = 0.0,
    ) -> list[T]:
        """Execute a batch judge prompt and parse a JSON array into Pydantic models."""
        ...

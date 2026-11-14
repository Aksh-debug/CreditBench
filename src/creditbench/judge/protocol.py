"""Protocol definition for LLM-as-a-judge clients."""

from typing import Protocol, TypeVar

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

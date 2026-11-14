"""Metric protocol abstraction for all CreditBench evaluation metrics."""

from typing import Protocol, TypeVar

InputT = TypeVar("InputT", contravariant=True)
OutputT = TypeVar("OutputT", covariant=True)


class Metric(Protocol[InputT, OutputT]):
    """Standard evaluation metric protocol."""

    async def compute(self, item: InputT) -> OutputT:
        """Compute the metric for the given input item."""
        ...

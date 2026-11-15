"""SystemUnderTest protocol defining the contract for CreditSense evaluators."""

from typing import Protocol, runtime_checkable

from creditbench.models import (
    PipelineInput,
    PipelineTrace,
    PolicyChunkSummary,
)


@runtime_checkable
class SystemUnderTest(Protocol):
    """Abstract interface for interacting with the CreditSense underwriting pipeline."""

    async def run_pipeline(
        self, input_data: PipelineInput, use_cache: bool = True
    ) -> PipelineTrace:
        """Run the underwriting pipeline statelessly and return the intermediate trace."""
        ...

    async def get_policy_chunks(self) -> list[PolicyChunkSummary]:
        """Fetch the list of policy chunks indexed in the SUT vector store."""
        ...

    async def get_sut_git_sha(self) -> str:
        """Fetch the git commit SHA reported by the SUT."""
        ...

    async def ping(self) -> bool:
        """Verify that the SUT is reachable and healthy."""
        ...

"""Typed exceptions for CreditBench."""


class CreditBenchError(Exception):
    """Base exception for all errors raised by CreditBench."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class SUTError(CreditBenchError):
    """Raised when an operation against the System Under Test fails."""


class SUTConnectionError(SUTError):
    """Raised when the SUT cannot be reached over the network."""


class SUTTimeoutError(SUTError):
    """Raised when a request to the SUT times out."""


class SUTAuthError(SUTError):
    """Raised when SUT authentication (e.g. EVAL_API_KEY) fails."""


class SUTResponseError(SUTError):
    """Raised when the SUT returns an unexpected or error HTTP response."""

    def __init__(self, message: str, status_code: int, response_body: str = "") -> None:
        detail = f": {response_body}" if response_body else ""
        super().__init__(f"{message} (status: {status_code}){detail}")
        self.status_code = status_code
        self.response_body = response_body


class SUTDailyLimitError(SUTError):
    """Raised when the SUT hits a daily or trial quota limit that should pause the run."""

    def __init__(
        self,
        message: str,
        provider: str = "Groq",
        reset_in: str = "unknown",
        status_code: int = 429,
        response_body: str = "",
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.reset_in = reset_in
        self.status_code = status_code
        self.response_body = response_body


class SUTUnreachableCircuitError(SUTError):
    """Raised when consecutive cases fail due to infrastructure/DB reachability errors."""

    def __init__(self, message: str, last_error: str = "") -> None:
        super().__init__(message)
        self.last_error = last_error


class ConfigurationError(CreditBenchError):
    """Raised when an invalid or missing configuration is encountered."""


class RunStoreError(CreditBenchError):
    """Raised when persisting or loading a run record fails."""

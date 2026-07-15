"""Domain-specific exceptions for the Video Service.

These errors cover all failure modes in the video processing service:
analyzer failures, planner failures, executor failures, and
unexpected errors.  Lower-level errors are wrapped in service-level
exceptions so callers deal with a single error hierarchy.
"""


class ServiceError(Exception):
    """Base exception for all Video Service errors."""

    def __init__(self, message: str) -> None:
        super().__init__(f"ServiceError: {message}")


class AnalyzerServiceError(ServiceError):
    """Raised when the Video Analyzer fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Analyzer failed: {detail}")


class PlannerServiceError(ServiceError):
    """Raised when the Frame Planner fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Planner failed: {detail}")


class ExecutorServiceError(ServiceError):
    """Raised when the FFmpeg Executor fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Executor failed: {detail}")


class InvalidRequestError(ServiceError):
    """Raised when the request parameters are invalid."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Invalid request: {detail}")

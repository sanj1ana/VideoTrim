"""Domain-specific exceptions for the Video Analyzer.

These errors cover all failure modes in video metadata extraction:
file issues, media issues, ffprobe failures, and invalid metadata.
"""


class AnalyzerError(Exception):
    """Base exception for all Video Analyzer errors."""

    def __init__(self, message: str) -> None:
        super().__init__(f"AnalyzerError: {message}")


class FileNotFoundError(AnalyzerError):
    """Raised when the video file does not exist."""

    def __init__(self, path: str) -> None:
        super().__init__(f"File not found: {path}")
        self.path = path


class UnsupportedMediaTypeError(AnalyzerError):
    """Raised when ffprobe cannot identify the media type."""

    def __init__(self, path: str, detail: str = "") -> None:
        msg = f"Unsupported media type: {path}"
        if detail:
            msg += f" - {detail}"
        super().__init__(msg)
        self.path = path


class CorruptedMediaError(AnalyzerError):
    """Raised when the media file is corrupted or unreadable."""

    def __init__(self, path: str, detail: str = "") -> None:
        msg = f"Corrupted media: {path}"
        if detail:
            msg += f" - {detail}"
        super().__init__(msg)
        self.path = path


class FFprobeError(AnalyzerError):
    """Raised when ffprobe execution fails."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"ffprobe failed: {detail}")


class InvalidMetadataError(AnalyzerError):
    """Raised when extracted metadata is incomplete or invalid."""

    def __init__(self, field: str, detail: str = "") -> None:
        msg = f"Invalid metadata: {field}"
        if detail:
            msg += f" - {detail}"
        super().__init__(msg)
        self.field = field

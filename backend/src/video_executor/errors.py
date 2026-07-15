"""Domain-specific exceptions for the Video Executor.

These errors cover all failure modes in FFmpeg-based frame removal:
missing binary, process failures, invalid paths, and interruptions.
"""


class ExecutorError(Exception):
    """Base exception for all Video Executor errors."""

    def __init__(self, message: str) -> None:
        super().__init__(f"ExecutorError: {message}")


class FFmpegError(ExecutorError):
    """Base exception for FFmpeg-related errors."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"FFmpeg error: {detail}")


class FFmpegNotFoundError(FFmpegError):
    """Raised when the ffmpeg binary is not found on PATH."""

    def __init__(self) -> None:
        super().__init__("ffmpeg not found on PATH")


class ProcessFailureError(FFmpegError):
    """Raised when ffmpeg exits with a non-zero return code."""

    def __init__(self, returncode: int, stderr: str) -> None:
        super().__init__(f"process failed (exit code {returncode})")
        self.returncode = returncode
        self.stderr = stderr


class InvalidInputError(ExecutorError):
    """Raised when the input file does not exist."""

    def __init__(self, path: str) -> None:
        super().__init__(f"Input file not found: {path}")
        self.path = path


class InvalidOutputPathError(ExecutorError):
    """Raised when the output directory does not exist."""

    def __init__(self, path: str) -> None:
        super().__init__(f"Output directory not found: {path}")
        self.path = path


class InterruptedExecutionError(FFmpegError):
    """Raised when ffmpeg execution is interrupted or times out."""

    def __init__(self, detail: str) -> None:
        super().__init__(f"Execution interrupted: {detail}")

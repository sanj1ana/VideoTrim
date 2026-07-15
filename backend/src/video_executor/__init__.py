"""Video Executor module — executes frame removal plans via FFmpeg.

This module consumes a ``FrameRemovalPlan`` and produces a processed
video file.  It never generates planning decisions — all planning
logic lives in the Frame Planner.

Public API:
    execute_removal(plan, metadata, input_path, output_path) -> ExecutionResult

Domain exceptions:
    ExecutorError, FFmpegError, FFmpegNotFoundError,
    ProcessFailureError, InvalidInputError, InvalidOutputPathError,
    InterruptedExecutionError
"""

from .errors import (
    ExecutorError,
    FFmpegError,
    FFmpegNotFoundError,
    InterruptedExecutionError,
    InvalidInputError,
    InvalidOutputPathError,
    ProcessFailureError,
)
from .executor import ExecutionResult, execute_removal

__all__ = [
    "ExecutionResult",
    "ExecutorError",
    "FFmpegError",
    "FFmpegNotFoundError",
    "InterruptedExecutionError",
    "InvalidInputError",
    "InvalidOutputPathError",
    "ProcessFailureError",
    "execute_removal",
]

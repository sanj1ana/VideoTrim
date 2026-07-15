"""FFmpeg Executor — executes frame removal plans.

This module consumes a ``FrameRemovalPlan`` exactly as provided
and produces a processed video via FFmpeg.  It never generates
planning decisions.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass

from src.frame_planner.models import FrameRemovalPlan, VideoMetadata

from .builder import build_ffmpeg_command, build_select_filter
from .errors import (
    ExecutorError,
    FFmpegNotFoundError,
    InterruptedExecutionError,
    InvalidInputError,
    InvalidOutputPathError,
    ProcessFailureError,
)

# Maximum time (seconds) to wait for ffmpeg to finish.
_TIMEOUT_SECONDS: int = 3600


@dataclass(frozen=True)
class ExecutionResult:
    """Result of a successful FFmpeg execution.

    Attributes:
        output_path: Path to the generated output file.
        frames_removed: Number of frames removed.
        total_frames: Original total frame count.
    """

    output_path: str
    frames_removed: int
    total_frames: int


def execute_removal(
    plan: FrameRemovalPlan,
    metadata: VideoMetadata,
    input_path: str,
    output_path: str,
) -> ExecutionResult:
    """Execute a frame removal plan using FFmpeg.

    Consumes the plan exactly as provided — no recalculation of
    distributions, no modification of the plan.

    Args:
        plan: Frame removal plan from the Frame Planner.
        metadata: Video metadata (for validation context).
        input_path: Path to the input video file.
        output_path: Path for the output video file.

    Returns:
        ExecutionResult with output path and frame counts.

    Raises:
        InvalidInputError: If the input file does not exist.
        InvalidOutputPathError: If the output directory does not exist.
        ExecutorError: If the plan contains invalid data.
        FFmpegNotFoundError: If ffmpeg is not on PATH.
        ProcessFailureError: If ffmpeg exits with non-zero code.
        InterruptedExecutionError: If execution is interrupted.
    """
    _validate_paths(input_path, output_path)
    _validate_plan(plan)

    select_filter = build_select_filter(plan.frames_to_remove)
    cmd = build_ffmpeg_command(input_path, output_path, select_filter)

    _run_ffmpeg(cmd)

    return ExecutionResult(
        output_path=output_path,
        frames_removed=plan.removal_count,
        total_frames=plan.total_frames,
    )


def _validate_paths(input_path: str, output_path: str) -> None:
    """Validate input and output paths exist.

    Args:
        input_path: Path to input video.
        output_path: Path to output video.

    Raises:
        InvalidInputError: If input file does not exist.
        InvalidOutputPathError: If output directory does not exist.
    """
    if not os.path.isfile(input_path):
        raise InvalidInputError(input_path)

    output_dir = os.path.dirname(output_path) or "."
    if not os.path.isdir(output_dir):
        raise InvalidOutputPathError(output_path)


def _validate_plan(plan: FrameRemovalPlan) -> None:
    """Validate plan data is consistent.

    Args:
        plan: Frame removal plan.

    Raises:
        ExecutorError: If plan data is invalid.
    """
    if plan.total_frames <= 0:
        raise ExecutorError(
            f"Invalid plan: total_frames must be positive, got {plan.total_frames}"
        )
    if plan.removal_count < 0:
        raise ExecutorError(
            f"Invalid plan: removal_count must be non-negative, got {plan.removal_count}"
        )
    if len(plan.frames_to_remove) > plan.total_frames:
        raise ExecutorError(
            f"Invalid plan: frames_to_remove ({len(plan.frames_to_remove)}) "
            f"> total_frames ({plan.total_frames})"
        )


def _run_ffmpeg(cmd: list[str]) -> None:
    """Run the FFmpeg subprocess.

    Args:
        cmd: Command-line arguments for ffmpeg.

    Raises:
        FFmpegNotFoundError: If ffmpeg binary is missing.
        InterruptedExecutionError: If execution times out or is interrupted.
        ProcessFailureError: If ffmpeg exits with non-zero code.
    """
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except OSError as exc:
        if isinstance(exc, FileNotFoundError):
            raise FFmpegNotFoundError() from exc
        raise InterruptedExecutionError(str(exc)) from exc
    except subprocess.TimeoutExpired as exc:
        raise InterruptedExecutionError(f"timed out after {_TIMEOUT_SECONDS}s") from exc
    except KeyboardInterrupt as exc:
        raise InterruptedExecutionError("interrupted by user") from exc

    if result.returncode != 0:
        raise ProcessFailureError(result.returncode, result.stderr)

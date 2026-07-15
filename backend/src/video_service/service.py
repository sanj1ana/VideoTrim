"""Video Service — orchestrates the complete video processing workflow.

Coordinates the Video Analyzer, Frame Planner, and FFmpeg Executor
into a single ``process_video`` call.  This module contains NO
planning algorithms, NO FFmpeg logic, and NO metadata parsing —
all business logic lives in the underlying modules.
"""

from __future__ import annotations

from src.frame_planner.errors import PlanningError, ValidationError
from src.frame_planner.models import (
    FrameRemovalPlan,
    PlannerConfig,
    Strategy,
    VideoMetadata,
)
from src.frame_planner.planner import plan_removal
from src.video_analyzer import analyze_video
from src.video_analyzer.errors import AnalyzerError
from src.video_executor import execute_removal
from src.video_executor.errors import ExecutorError

from .errors import (
    AnalyzerServiceError,
    ExecutorServiceError,
    InvalidRequestError,
    PlannerServiceError,
)
from .models import ProcessingResult, ProcessingStatus
from .progress import ProgressCallback, emit_progress


def process_video(
    input_path: str,
    output_path: str,
    removal_percentage: float,
    strategy: str = "distributed",
    seed: int | None = None,
    block_size: int = 30,
    min_gap: int = 1,
    on_progress: ProgressCallback | None = None,
) -> ProcessingResult:
    """Process a video file by removing frames according to the plan.

    Orchestrates the complete pipeline: validate request → analyze
    video → build config → plan removal → execute FFmpeg.  Returns
    a ``ProcessingResult`` with all intermediate data.

    Args:
        input_path: Path to the input video file.
        output_path: Path for the output video file.
        removal_percentage: Percentage of frames to remove (0.0 < pct <= 50.0).
        strategy: Distribution strategy ("distributed", "random", "uniform").
        seed: Random seed for deterministic behavior. None generates random.
        block_size: Base block size in frames (>= 1).
        min_gap: Minimum frames between removals (>= 0).
        on_progress: Optional callback for progress reporting.

    Returns:
        ProcessingResult with metadata, plan, and execution result.

    Raises:
        InvalidRequestError: If request parameters are invalid.
        AnalyzerServiceError: If video analysis fails.
        PlannerServiceError: If frame planning fails.
        ExecutorServiceError: If FFmpeg execution fails.
    """
    # ── Step 1: Validate request ────────────────────────────────────────
    emit_progress(on_progress, ProcessingStatus.INITIALIZING, "Validating request")
    _validate_request(input_path, output_path, removal_percentage, strategy)

    # ── Step 2: Analyze video ───────────────────────────────────────────
    emit_progress(
        on_progress, ProcessingStatus.ANALYZING_VIDEO, "Analyzing video metadata"
    )
    metadata = _run_analyzer(input_path)

    # ── Step 3: Build config ────────────────────────────────────────────
    config = _build_config(removal_percentage, strategy, seed, block_size, min_gap)

    # ── Step 4: Plan removal ────────────────────────────────────────────
    emit_progress(on_progress, ProcessingStatus.PLANNING, "Planning frame removal")
    plan = _run_planner(metadata, config)

    # ── Step 5: Execute FFmpeg ──────────────────────────────────────────
    emit_progress(on_progress, ProcessingStatus.EXECUTING_FFMPEG, "Executing FFmpeg")
    execution_result = _run_executor(plan, metadata, input_path, output_path)

    # ── Step 6: Return result ───────────────────────────────────────────
    emit_progress(on_progress, ProcessingStatus.COMPLETED, "Processing complete")

    return ProcessingResult(
        input_path=input_path,
        output_path=output_path,
        metadata=metadata,
        plan=plan,
        execution_result=execution_result,
    )


# ── Private helpers ────────────────────────────────────────────────────


def _validate_request(
    input_path: str,
    output_path: str,
    removal_percentage: float,
    strategy: str,
) -> None:
    """Validate request parameters.

    Args:
        input_path: Path to input video.
        output_path: Path for output video.
        removal_percentage: Removal percentage.
        strategy: Strategy name.

    Raises:
        InvalidRequestError: If any parameter is invalid.
    """
    if not isinstance(input_path, str) or not input_path:
        raise InvalidRequestError("input_path must be a non-empty string")
    if not isinstance(output_path, str) or not output_path:
        raise InvalidRequestError("output_path must be a non-empty string")
    if not isinstance(removal_percentage, (int, float)):
        raise InvalidRequestError("removal_percentage must be a number")
    if removal_percentage <= 0.0 or removal_percentage > 50.0:
        raise InvalidRequestError(
            f"removal_percentage must be in (0.0, 50.0], got {removal_percentage}"
        )
    valid_strategies = {"distributed", "random", "uniform"}
    if strategy not in valid_strategies:
        raise InvalidRequestError(
            f"strategy must be one of {valid_strategies}, got '{strategy}'"
        )


def _run_analyzer(input_path: str) -> VideoMetadata:
    """Run the Video Analyzer and wrap errors.

    Args:
        input_path: Path to input video.

    Returns:
        VideoMetadata from the analyzer.

    Raises:
        AnalyzerServiceError: If analysis fails.
    """
    try:
        return analyze_video(input_path)
    except AnalyzerError as exc:
        raise AnalyzerServiceError(str(exc)) from exc


def _build_config(
    removal_percentage: float,
    strategy: str,
    seed: int | None,
    block_size: int,
    min_gap: int,
) -> PlannerConfig:
    """Build a PlannerConfig from service parameters.

    Args:
        removal_percentage: Removal percentage.
        strategy: Strategy name string.
        seed: Optional random seed.
        block_size: Block size.
        min_gap: Minimum gap.

    Returns:
        PlannerConfig instance.
    """
    strategy_enum = Strategy(strategy)
    return PlannerConfig(
        removal_percentage=removal_percentage,
        seed=seed,
        block_size=block_size,
        min_gap=min_gap,
        strategy=strategy_enum,
    )


def _run_planner(
    metadata: VideoMetadata,
    config: PlannerConfig,
) -> FrameRemovalPlan:
    """Run the Frame Planner and wrap errors.

    Args:
        metadata: Video metadata.
        config: Planner configuration.

    Returns:
        FrameRemovalPlan from the planner.

    Raises:
        PlannerServiceError: If planning fails.
    """
    try:
        return plan_removal(metadata, config)
    except (ValidationError, PlanningError) as exc:
        raise PlannerServiceError(str(exc)) from exc


def _run_executor(
    plan: FrameRemovalPlan,
    metadata: VideoMetadata,
    input_path: str,
    output_path: str,
):
    """Run the FFmpeg Executor and wrap errors.

    Args:
        plan: Frame removal plan.
        metadata: Video metadata.
        input_path: Path to input video.
        output_path: Path for output video.

    Returns:
        ExecutionResult from the executor.

    Raises:
        ExecutorServiceError: If execution fails.
    """
    try:
        return execute_removal(plan, metadata, input_path, output_path)
    except ExecutorError as exc:
        raise ExecutorServiceError(str(exc)) from exc

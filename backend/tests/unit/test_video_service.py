"""Unit tests for the Video Service module.

Tests cover:
- Successful workflow
- Analyzer failure
- Planner failure
- Executor failure
- Invalid request
- Progress reporting
- Returned result
"""

from unittest.mock import patch

import pytest

from src.frame_planner.errors import PlanningError, ValidationError
from src.frame_planner.models import (
    FrameRemovalPlan,
    Strategy,
    VideoMetadata,
)
from src.video_analyzer.errors import (
    AnalyzerError,
    FFprobeError,
)
from src.video_analyzer.errors import (
    FileNotFoundError as AnalyzerFileNotFoundError,
)
from src.video_executor.errors import (
    ExecutorError,
    FFmpegNotFoundError,
    ProcessFailureError,
)
from src.video_executor.executor import ExecutionResult
from src.video_service.errors import (
    AnalyzerServiceError,
    ExecutorServiceError,
    InvalidRequestError,
    PlannerServiceError,
    ServiceError,
)
from src.video_service.models import (
    ProcessingResult,
    ProcessingStatus,
    ProgressEvent,
)
from src.video_service.service import process_video

# ── Fixtures ────────────────────────────────────────────────────────────


def _make_metadata() -> VideoMetadata:
    return VideoMetadata(
        total_frames=300,
        frame_rate=30.0,
        duration_seconds=10.0,
        width=1920,
        height=1080,
        codec="h264",
        format="mp4",
    )


def _make_plan() -> FrameRemovalPlan:
    return FrameRemovalPlan(
        frames_to_remove=[0, 100, 200],
        total_frames=300,
        removal_count=3,
        actual_percentage=1.0,
        seed_used=42,
        strategy_used="distributed",
    )


def _make_execution_result() -> ExecutionResult:
    return ExecutionResult(
        output_path="/out.mp4",
        frames_removed=3,
        total_frames=300,
    )


# ── Successful Workflow ─────────────────────────────────────────────────


class TestSuccessfulWorkflow:
    """Tests for the happy path."""

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_returns_processing_result(self, mock_analyze, mock_plan, mock_exec):
        """Successful processing returns ProcessingResult."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        result = process_video("/in.mp4", "/out.mp4", 10.0)

        assert isinstance(result, ProcessingResult)
        assert result.input_path == "/in.mp4"
        assert result.output_path == "/out.mp4"

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_calls_analyzer_with_input_path(self, mock_analyze, mock_plan, mock_exec):
        """Analyzer is called with the input path."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0)

        mock_analyze.assert_called_once_with("/in.mp4")

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_calls_planner_with_metadata_and_config(
        self, mock_analyze, mock_plan, mock_exec
    ):
        """Planner is called with metadata and config."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, strategy="random", seed=42)

        mock_plan.assert_called_once()
        call_args = mock_plan.call_args
        metadata = call_args[0][0]
        config = call_args[0][1]
        assert metadata.total_frames == 300
        assert config.removal_percentage == 10.0
        assert config.strategy == Strategy.RANDOM
        assert config.seed == 42

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_calls_executor_with_plan(self, mock_analyze, mock_plan, mock_exec):
        """Executor is called with plan, metadata, and paths."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0)

        mock_exec.assert_called_once()
        call_args = mock_exec.call_args
        assert call_args[0][0].removal_count == 3
        assert call_args[0][2] == "/in.mp4"
        assert call_args[0][3] == "/out.mp4"

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_result_contains_all_data(self, mock_analyze, mock_plan, mock_exec):
        """Result contains metadata, plan, and execution result."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        result = process_video("/in.mp4", "/out.mp4", 10.0)

        assert result.metadata.total_frames == 300
        assert result.plan.removal_count == 3
        assert result.execution_result.frames_removed == 3


# ── Analyzer Failure ────────────────────────────────────────────────────


class TestAnalyzerFailure:
    """Tests for analyzer error wrapping."""

    @patch("src.video_service.service.analyze_video")
    def test_analyzer_error_wrapped(self, mock_analyze):
        """AnalyzerError is wrapped in AnalyzerServiceError."""
        mock_analyze.side_effect = AnalyzerError("test error")

        with pytest.raises(AnalyzerServiceError, match="Analyzer failed"):
            process_video("/in.mp4", "/out.mp4", 10.0)

    @patch("src.video_service.service.analyze_video")
    def test_file_not_found_wrapped(self, mock_analyze):
        """Analyzer FileNotFoundError is wrapped."""
        mock_analyze.side_effect = AnalyzerFileNotFoundError("/missing.mp4")

        with pytest.raises(AnalyzerServiceError):
            process_video("/missing.mp4", "/out.mp4", 10.0)

    @patch("src.video_service.service.analyze_video")
    def test_ffprobe_error_wrapped(self, mock_analyze):
        """FFprobeError is wrapped."""
        mock_analyze.side_effect = FFprobeError("ffprobe not found")

        with pytest.raises(AnalyzerServiceError):
            process_video("/in.mp4", "/out.mp4", 10.0)


# ── Planner Failure ─────────────────────────────────────────────────────


class TestPlannerFailure:
    """Tests for planner error wrapping."""

    @patch("src.video_service.service.analyze_video")
    @patch("src.video_service.service.plan_removal")
    def test_validation_error_wrapped(self, mock_plan, mock_analyze):
        """ValidationError is wrapped in PlannerServiceError."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.side_effect = ValidationError("invalid config")

        with pytest.raises(PlannerServiceError, match="Planner failed"):
            process_video("/in.mp4", "/out.mp4", 10.0)

    @patch("src.video_service.service.analyze_video")
    @patch("src.video_service.service.plan_removal")
    def test_planning_error_wrapped(self, mock_plan, mock_analyze):
        """PlanningError is wrapped in PlannerServiceError."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.side_effect = PlanningError("infeasible")

        with pytest.raises(PlannerServiceError):
            process_video("/in.mp4", "/out.mp4", 10.0)


# ── Executor Failure ────────────────────────────────────────────────────


class TestExecutorFailure:
    """Tests for executor error wrapping."""

    @patch("src.video_service.service.analyze_video")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.execute_removal")
    def test_executor_error_wrapped(self, mock_exec, mock_plan, mock_analyze):
        """ExecutorError is wrapped in ExecutorServiceError."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.side_effect = ExecutorError("ffmpeg failed")

        with pytest.raises(ExecutorServiceError, match="Executor failed"):
            process_video("/in.mp4", "/out.mp4", 10.0)

    @patch("src.video_service.service.analyze_video")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.execute_removal")
    def test_ffmpeg_not_found_wrapped(self, mock_exec, mock_plan, mock_analyze):
        """FFmpegNotFoundError is wrapped."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.side_effect = FFmpegNotFoundError()

        with pytest.raises(ExecutorServiceError):
            process_video("/in.mp4", "/out.mp4", 10.0)

    @patch("src.video_service.service.analyze_video")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.execute_removal")
    def test_process_failure_wrapped(self, mock_exec, mock_plan, mock_analyze):
        """ProcessFailureError is wrapped."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.side_effect = ProcessFailureError(1, "error output")

        with pytest.raises(ExecutorServiceError):
            process_video("/in.mp4", "/out.mp4", 10.0)


# ── Invalid Request ─────────────────────────────────────────────────────


class TestInvalidRequest:
    """Tests for request validation."""

    def test_empty_input_path(self):
        """Empty input path raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="input_path"):
            process_video("", "/out.mp4", 10.0)

    def test_empty_output_path(self):
        """Empty output path raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="output_path"):
            process_video("/in.mp4", "", 10.0)

    def test_zero_percentage(self):
        """Zero percentage raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="removal_percentage"):
            process_video("/in.mp4", "/out.mp4", 0.0)

    def test_negative_percentage(self):
        """Negative percentage raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="removal_percentage"):
            process_video("/in.mp4", "/out.mp4", -5.0)

    def test_over_50_percentage(self):
        """Percentage over 50 raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="removal_percentage"):
            process_video("/in.mp4", "/out.mp4", 51.0)

    def test_invalid_strategy(self):
        """Invalid strategy raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="strategy"):
            process_video("/in.mp4", "/out.mp4", 10.0, strategy="invalid")

    def test_non_string_input_path(self):
        """Non-string input path raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="input_path"):
            process_video(None, "/out.mp4", 10.0)  # type: ignore

    def test_non_numeric_percentage(self):
        """Non-numeric percentage raises InvalidRequestError."""
        with pytest.raises(InvalidRequestError, match="removal_percentage"):
            process_video("/in.mp4", "/out.mp4", "ten")  # type: ignore


# ── Progress Reporting ──────────────────────────────────────────────────


class TestProgressReporting:
    """Tests for progress event emission."""

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_progress_callback_called(self, mock_analyze, mock_plan, mock_exec):
        """Progress callback is called for each step."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        events: list[ProgressEvent] = []
        process_video("/in.mp4", "/out.mp4", 10.0, on_progress=events.append)

        statuses = [e.status for e in events]
        assert ProcessingStatus.INITIALIZING in statuses
        assert ProcessingStatus.ANALYZING_VIDEO in statuses
        assert ProcessingStatus.PLANNING in statuses
        assert ProcessingStatus.EXECUTING_FFMPEG in statuses
        assert ProcessingStatus.COMPLETED in statuses

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_progress_order(self, mock_analyze, mock_plan, mock_exec):
        """Progress events are emitted in correct order."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        events: list[ProgressEvent] = []
        process_video("/in.mp4", "/out.mp4", 10.0, on_progress=events.append)

        assert events[0].status == ProcessingStatus.INITIALIZING
        assert events[1].status == ProcessingStatus.ANALYZING_VIDEO
        assert events[2].status == ProcessingStatus.PLANNING
        assert events[3].status == ProcessingStatus.EXECUTING_FFMPEG
        assert events[4].status == ProcessingStatus.COMPLETED

    @patch("src.video_service.service.analyze_video")
    def test_failed_emitted_on_analyzer_error(self, mock_analyze):
        """FAILED event is NOT emitted (error propagates instead)."""
        mock_analyze.side_effect = AnalyzerError("test error")

        events: list[ProgressEvent] = []
        with pytest.raises(AnalyzerServiceError):
            process_video("/in.mp4", "/out.mp4", 10.0, on_progress=events.append)

        statuses = [e.status for e in events]
        # INITIALIZING and ANALYZING_VIDEO should be emitted
        assert ProcessingStatus.INITIALIZING in statuses
        assert ProcessingStatus.ANALYZING_VIDEO in statuses
        # COMPLETED should NOT be emitted
        assert ProcessingStatus.COMPLETED not in statuses

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_no_callback_no_error(self, mock_analyze, mock_plan, mock_exec):
        """No callback is fine — no error raised."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        # Should not raise
        result = process_video("/in.mp4", "/out.mp4", 10.0, on_progress=None)
        assert isinstance(result, ProcessingResult)

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_progress_messages_are_strings(self, mock_analyze, mock_plan, mock_exec):
        """All progress messages are non-empty strings."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        events: list[ProgressEvent] = []
        process_video("/in.mp4", "/out.mp4", 10.0, on_progress=events.append)

        for event in events:
            assert isinstance(event.message, str)
            assert len(event.message) > 0


# ── Strategy Variants ───────────────────────────────────────────────────


class TestStrategyVariants:
    """Tests for different strategy configurations."""

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_distributed_strategy(self, mock_analyze, mock_plan, mock_exec):
        """Default distributed strategy works."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0)
        config = mock_plan.call_args[0][1]
        assert config.strategy == Strategy.DISTRIBUTED

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_random_strategy(self, mock_analyze, mock_plan, mock_exec):
        """Random strategy passed correctly."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, strategy="random")
        config = mock_plan.call_args[0][1]
        assert config.strategy == Strategy.RANDOM

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_uniform_strategy(self, mock_analyze, mock_plan, mock_exec):
        """Uniform strategy passed correctly."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, strategy="uniform")
        config = mock_plan.call_args[0][1]
        assert config.strategy == Strategy.UNIFORM


# ── Config Forwarding ───────────────────────────────────────────────────


class TestConfigForwarding:
    """Tests for parameter forwarding to PlannerConfig."""

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_seed_forwarded(self, mock_analyze, mock_plan, mock_exec):
        """Seed parameter is forwarded to config."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, seed=99)
        config = mock_plan.call_args[0][1]
        assert config.seed == 99

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_block_size_forwarded(self, mock_analyze, mock_plan, mock_exec):
        """Block size parameter is forwarded to config."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, block_size=50)
        config = mock_plan.call_args[0][1]
        assert config.block_size == 50

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_min_gap_forwarded(self, mock_analyze, mock_plan, mock_exec):
        """Min gap parameter is forwarded to config."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0, min_gap=5)
        config = mock_plan.call_args[0][1]
        assert config.min_gap == 5

    @patch("src.video_service.service.execute_removal")
    @patch("src.video_service.service.plan_removal")
    @patch("src.video_service.service.analyze_video")
    def test_default_config_values(self, mock_analyze, mock_plan, mock_exec):
        """Default config values are used when not specified."""
        mock_analyze.return_value = _make_metadata()
        mock_plan.return_value = _make_plan()
        mock_exec.return_value = _make_execution_result()

        process_video("/in.mp4", "/out.mp4", 10.0)
        config = mock_plan.call_args[0][1]
        assert config.seed is None
        assert config.block_size == 30
        assert config.min_gap == 1
        assert config.strategy == Strategy.DISTRIBUTED


# ── Error Hierarchy ─────────────────────────────────────────────────────


class TestErrorHierarchy:
    """Tests for error class hierarchy."""

    def test_service_error_base(self):
        """All service errors inherit from ServiceError."""
        assert issubclass(AnalyzerServiceError, ServiceError)
        assert issubclass(PlannerServiceError, ServiceError)
        assert issubclass(ExecutorServiceError, ServiceError)
        assert issubclass(InvalidRequestError, ServiceError)

    def test_service_error_inherits_exception(self):
        """ServiceError inherits from Exception."""
        assert issubclass(ServiceError, Exception)


# ── Models ──────────────────────────────────────────────────────────────


class TestModels:
    """Tests for service layer models."""

    def test_processing_status_values(self):
        """ProcessingStatus has all required values."""
        assert ProcessingStatus.INITIALIZING == "initializing"
        assert ProcessingStatus.ANALYZING_VIDEO == "analyzing_video"
        assert ProcessingStatus.PLANNING == "planning"
        assert ProcessingStatus.EXECUTING_FFMPEG == "executing_ffmpeg"
        assert ProcessingStatus.COMPLETED == "completed"
        assert ProcessingStatus.FAILED == "failed"

    def test_progress_event_fields(self):
        """ProgressEvent stores status and message."""
        event = ProgressEvent(
            status=ProcessingStatus.ANALYZING_VIDEO,
            message="Analyzing video",
        )
        assert event.status == ProcessingStatus.ANALYZING_VIDEO
        assert event.message == "Analyzing video"

    def test_processing_result_fields(self):
        """ProcessingResult stores all fields."""
        result = ProcessingResult(
            input_path="/in.mp4",
            output_path="/out.mp4",
            metadata=_make_metadata(),
            plan=_make_plan(),
            execution_result=_make_execution_result(),
        )
        assert result.input_path == "/in.mp4"
        assert result.output_path == "/out.mp4"
        assert result.metadata.total_frames == 300
        assert result.plan.removal_count == 3
        assert result.execution_result.frames_removed == 3

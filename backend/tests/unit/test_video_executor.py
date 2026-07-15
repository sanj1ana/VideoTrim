"""Unit tests for the Video Executor module.

Tests cover:
- Command builder: filter generation, command assembly
- Executor: subprocess mocking, error handling, validation
- Errors: formatting, attributes, hierarchy
"""

import subprocess
from unittest.mock import MagicMock, patch

import pytest

from src.frame_planner.models import FrameRemovalPlan, VideoMetadata
from src.video_executor.builder import build_ffmpeg_command, build_select_filter
from src.video_executor.errors import (
    ExecutorError,
    FFmpegError,
    FFmpegNotFoundError,
    InterruptedExecutionError,
    InvalidInputError,
    InvalidOutputPathError,
    ProcessFailureError,
)
from src.video_executor.executor import ExecutionResult, execute_removal

# ── Fixtures ────────────────────────────────────────────────────────────


def _make_plan(
    frames_to_remove: list[int] | None = None,
    total_frames: int = 300,
    removal_count: int = 3,
) -> FrameRemovalPlan:
    """Create a minimal FrameRemovalPlan for testing."""
    if frames_to_remove is None:
        frames_to_remove = [0, 100, 200]
    return FrameRemovalPlan(
        frames_to_remove=frames_to_remove,
        total_frames=total_frames,
        removal_count=removal_count,
        actual_percentage=1.0,
        seed_used=42,
        strategy_used="distributed",
    )


def _make_metadata() -> VideoMetadata:
    """Create a minimal VideoMetadata for testing."""
    return VideoMetadata(
        total_frames=300,
        frame_rate=30.0,
        duration_seconds=10.0,
        width=1920,
        height=1080,
        codec="h264",
        format="mp4",
    )


# ── Command Builder Tests ───────────────────────────────────────────────


class TestBuildSelectFilter:
    """Tests for build_select_filter function."""

    def test_single_frame(self):
        """Single frame removal produces correct filter."""
        result = build_select_filter([5])
        assert result == "select='not(eq(n\\,5))'"

    def test_multiple_frames(self):
        """Multiple frame removals joined with +."""
        result = build_select_filter([0, 100, 200])
        expected = "select='not(eq(n\\,0)+eq(n\\,100)+eq(n\\,200))'"
        assert result == expected

    def test_consecutive_frames(self):
        """Consecutive frames are handled correctly."""
        result = build_select_filter([10, 11, 12])
        expected = "select='not(eq(n\\,10)+eq(n\\,11)+eq(n\\,12))'"
        assert result == expected

    def test_empty_raises(self):
        """Empty removal list raises ValueError."""
        with pytest.raises(ValueError, match="must not be empty"):
            build_select_filter([])

    def test_zero_frame_index(self):
        """Frame index 0 is valid."""
        result = build_select_filter([0])
        assert "eq(n\\,0)" in result

    def test_large_frame_index(self):
        """Large frame indices are handled."""
        result = build_select_filter([999999])
        assert "eq(n\\,999999)" in result


class TestBuildFfmepgCommand:
    """Tests for build_ffmpeg_command function."""

    def test_basic_command_structure(self):
        """Command contains all required elements."""
        cmd = build_ffmpeg_command("/in.mp4", "/out.mp4", "select='not(eq(n\\,0))'")
        assert cmd[0] == "ffmpeg"
        assert "-y" in cmd
        assert "-nostdin" in cmd
        assert "-i" in cmd
        assert "/in.mp4" in cmd
        assert "-filter_complex" in cmd
        assert "-map" in cmd
        assert "[out]" in cmd
        assert "-c:a" in cmd
        assert "copy" in cmd
        assert "/out.mp4" in cmd

    def test_filter_complex_format(self):
        """Filter complex includes select and setpts."""
        cmd = build_ffmpeg_command("/in.mp4", "/out.mp4", "select='not(eq(n\\,5))'")
        filter_idx = cmd.index("-filter_complex") + 1
        filter_expr = cmd[filter_idx]
        assert "[0:v]" in filter_expr
        assert "select=" in filter_expr
        assert "setpts=N/FRAME_RATE/TB" in filter_expr
        assert "[out]" in filter_expr

    def test_input_path_preserved(self):
        """Input path appears after -i flag."""
        cmd = build_ffmpeg_command("/test/in.mkv", "/test/out.mkv", "sel")
        i_idx = cmd.index("-i")
        assert cmd[i_idx + 1] == "/test/in.mkv"

    def test_output_path_last(self):
        """Output path is the last argument."""
        cmd = build_ffmpeg_command("/in.mp4", "/out.mp4", "sel")
        assert cmd[-1] == "/out.mp4"

    def test_audio_copy(self):
        """Audio stream is copied, not re-encoded."""
        cmd = build_ffmpeg_command("/in.mp4", "/out.mp4", "sel")
        a_idx = cmd.index("-c:a")
        assert cmd[a_idx + 1] == "copy"


# ── Executor Tests ──────────────────────────────────────────────────────


class TestExecuteRemoval:
    """Tests for execute_removal function."""

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_successful_execution(self, mock_isfile, mock_isdir, mock_run):
        """Successful execution returns ExecutionResult."""
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        plan = _make_plan()
        result = execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

        assert isinstance(result, ExecutionResult)
        assert result.output_path == "/out.mp4"
        assert result.frames_removed == 3
        assert result.total_frames == 300

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_subprocess_called_correctly(self, mock_isfile, mock_isdir, mock_run):
        """FFmpeg is called with correct arguments."""
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        plan = _make_plan(frames_to_remove=[0, 50, 100])
        execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

        mock_run.assert_called_once()
        cmd = mock_run.call_args[0][0]
        assert cmd[0] == "ffmpeg"
        assert "-i" in cmd
        assert "/in.mp4" in cmd
        assert "/out.mp4" in cmd

    @patch("src.video_executor.executor.os.path.isfile", return_value=False)
    def test_input_not_found(self, mock_isfile):
        """Missing input file raises InvalidInputError."""
        plan = _make_plan()
        with pytest.raises(InvalidInputError):
            execute_removal(plan, _make_metadata(), "/missing.mp4", "/out.mp4")

    @patch("src.video_executor.executor.os.path.isdir", return_value=False)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_output_dir_not_found(self, mock_isfile, mock_isdir):
        """Missing output directory raises InvalidOutputPathError."""
        plan = _make_plan()
        with pytest.raises(InvalidOutputPathError):
            execute_removal(plan, _make_metadata(), "/in.mp4", "/bad/dir/out.mp4")

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_ffmpeg_not_found(self, mock_isfile, mock_isdir, mock_run):
        """Missing ffmpeg binary raises FFmpegNotFoundError."""
        mock_run.side_effect = FileNotFoundError("No such file")
        plan = _make_plan()
        with pytest.raises(FFmpegNotFoundError):
            execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_process_failure(self, mock_isfile, mock_isdir, mock_run):
        """Non-zero exit code raises ProcessFailureError."""
        mock_run.return_value = MagicMock(
            returncode=1, stdout="", stderr="Invalid data"
        )
        plan = _make_plan()
        with pytest.raises(ProcessFailureError) as exc_info:
            execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")
        assert exc_info.value.returncode == 1
        assert "Invalid data" in exc_info.value.stderr

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_timeout_raises_interrupted(self, mock_isfile, mock_isdir, mock_run):
        """Timeout raises InterruptedExecutionError."""
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="ffmpeg", timeout=3600)
        plan = _make_plan()
        with pytest.raises(InterruptedExecutionError, match="timed out"):
            execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_keyboard_interrupt(self, mock_isfile, mock_isdir, mock_run):
        """KeyboardInterrupt raises InterruptedExecutionError."""
        mock_run.side_effect = KeyboardInterrupt()
        plan = _make_plan()
        with pytest.raises(InterruptedExecutionError, match="interrupted"):
            execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

    @patch("src.video_executor.executor.subprocess.run")
    @patch("src.video_executor.executor.os.path.isdir", return_value=True)
    @patch("src.video_executor.executor.os.path.isfile", return_value=True)
    def test_os_error_generic(self, mock_isfile, mock_isdir, mock_run):
        """Generic OS error raises InterruptedExecutionError."""
        mock_run.side_effect = OSError("permission denied")
        plan = _make_plan()
        with pytest.raises(InterruptedExecutionError):
            execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")

    def test_frames_to_remove_exceeds_total(self):
        """frames_to_remove > total_frames raises ExecutorError."""
        plan = _make_plan(
            frames_to_remove=[0, 1, 2, 3],
            total_frames=3,
            removal_count=4,
        )
        with pytest.raises(ExecutorError, match="frames_to_remove"):
            with patch("src.video_executor.executor.os.path.isfile", return_value=True):
                with patch(
                    "src.video_executor.executor.os.path.isdir", return_value=True
                ):
                    execute_removal(plan, _make_metadata(), "/in.mp4", "/out.mp4")


# ── Error Class Tests ───────────────────────────────────────────────────


class TestExecutorErrors:
    """Tests for exception hierarchy and formatting."""

    def test_executor_error_prefix(self):
        """ExecutorError has correct prefix."""
        err = ExecutorError("test error")
        assert str(err) == "ExecutorError: test error"

    def test_ffmpeg_error_inherits_executor_error(self):
        """FFmpegError inherits from ExecutorError."""
        assert issubclass(FFmpegError, ExecutorError)

    def test_ffmpeg_not_found_inherits_ffmpeg_error(self):
        """FFmpegNotFoundError inherits from FFmpegError."""
        assert issubclass(FFmpegNotFoundError, FFmpegError)

    def test_process_failure_inherits_ffmpeg_error(self):
        """ProcessFailureError inherits from FFmpegError."""
        assert issubclass(ProcessFailureError, FFmpegError)

    def test_invalid_input_inherits_executor_error(self):
        """InvalidInputError inherits from ExecutorError."""
        assert issubclass(InvalidInputError, ExecutorError)

    def test_invalid_output_path_inherits_executor_error(self):
        """InvalidOutputPathError inherits from ExecutorError."""
        assert issubclass(InvalidOutputPathError, ExecutorError)

    def test_interrupted_inherits_ffmpeg_error(self):
        """InterruptedExecutionError inherits from FFmpegError."""
        assert issubclass(InterruptedExecutionError, FFmpegError)

    def test_ffmpeg_not_found_message(self):
        """FFmpegNotFoundError has correct message."""
        err = FFmpegNotFoundError()
        assert "not found" in str(err)

    def test_process_failure_attributes(self):
        """ProcessFailureError stores returncode and stderr."""
        err = ProcessFailureError(1, "some error output")
        assert err.returncode == 1
        assert err.stderr == "some error output"

    def test_invalid_input_path_attribute(self):
        """InvalidInputError stores path."""
        err = InvalidInputError("/test.mp4")
        assert err.path == "/test.mp4"

    def test_invalid_output_path_attribute(self):
        """InvalidOutputPathError stores path."""
        err = InvalidOutputPathError("/bad/dir/out.mp4")
        assert err.path == "/bad/dir/out.mp4"

    def test_interrupted_execution_message(self):
        """InterruptedExecutionError has correct message."""
        err = InterruptedExecutionError("timed out")
        assert "timed out" in str(err)


# ── ExecutionResult Tests ───────────────────────────────────────────────


class TestExecutionResult:
    """Tests for ExecutionResult dataclass."""

    def test_fields(self):
        """ExecutionResult stores all fields."""
        result = ExecutionResult(
            output_path="/out.mp4", frames_removed=10, total_frames=300
        )
        assert result.output_path == "/out.mp4"
        assert result.frames_removed == 10
        assert result.total_frames == 300

    def test_frozen(self):
        """ExecutionResult is immutable."""
        result = ExecutionResult("/out.mp4", 10, 300)
        with pytest.raises(AttributeError):
            result.output_path = "/other.mp4"

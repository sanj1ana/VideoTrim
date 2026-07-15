"""Unit tests for the Video Analyzer ffprobe wrapper.

Tests cover:
- run_ffprobe: successful execution
- File not found handling
- FFprobe not found on PATH
- Timeout handling
- Non-zero exit code handling
- Corrupted output handling
- Empty output handling
- Missing streams/format in output
"""

import json
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from src.video_analyzer.errors import (
    CorruptedMediaError,
    FFprobeError,
    UnsupportedMediaTypeError,
)
from src.video_analyzer.errors import (
    FileNotFoundError as AnalyzerFileNotFoundError,
)
from src.video_analyzer.ffprobe import run_ffprobe

SAMPLE_OUTPUT = {
    "streams": [
        {
            "codec_type": "video",
            "codec_name": "h264",
            "width": 1920,
            "height": 1080,
        }
    ],
    "format": {
        "format_name": "mp4",
        "duration": "10.0",
    },
}


class TestRunFfprobe:
    """Tests for run_ffprobe function."""

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_successful_execution(self, mock_isfile, mock_run):
        """Successful ffprobe call returns parsed JSON."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(SAMPLE_OUTPUT),
            stderr="",
        )
        result = run_ffprobe("/path/to/video.mp4")
        assert result == SAMPLE_OUTPUT
        mock_run.assert_called_once()

    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=False)
    def test_file_not_found(self, mock_isfile):
        """Missing file raises FileNotFoundError."""
        with pytest.raises(AnalyzerFileNotFoundError):
            run_ffprobe("/nonexistent/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_ffprobe_not_on_path(self, mock_isfile, mock_run):
        """ffprobe not found raises FFprobeError."""
        mock_run.side_effect = OSError(2, "No such file or directory")
        with pytest.raises(FFprobeError, match="not found"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_ffprobe_timeout(self, mock_isfile, mock_run):
        """Timeout raises FFprobeError."""
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="ffprobe", timeout=30)
        with pytest.raises(FFprobeError, match="timed out"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_os_error(self, mock_isfile, mock_run):
        """OS error raises FFprobeError."""
        mock_run.side_effect = OSError("permission denied")
        with pytest.raises(FFprobeError, match="subprocess error"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_invalid_data_found(self, mock_isfile, mock_run):
        """'Invalid data found' in stderr raises CorruptedMediaError."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="Invalid data found when processing input",
        )
        with pytest.raises(CorruptedMediaError):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_unsupported_media_type(self, mock_isfile, mock_run):
        """Non-zero exit code without known error raises UnsupportedMediaTypeError."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="some other error",
        )
        with pytest.raises(UnsupportedMediaTypeError):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_empty_output(self, mock_isfile, mock_run):
        """Empty stdout raises UnsupportedMediaTypeError."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="",
            stderr="",
        )
        with pytest.raises(UnsupportedMediaTypeError, match="empty output"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_invalid_json(self, mock_isfile, mock_run):
        """Invalid JSON output raises CorruptedMediaError."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="not valid json",
            stderr="",
        )
        with pytest.raises(CorruptedMediaError, match="invalid JSON"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_missing_streams_key(self, mock_isfile, mock_run):
        """Missing 'streams' key raises UnsupportedMediaTypeError."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps({"format": {"format_name": "mp4"}}),
            stderr="",
        )
        with pytest.raises(UnsupportedMediaTypeError, match="missing streams"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_missing_format_key(self, mock_isfile, mock_run):
        """Missing 'format' key raises UnsupportedMediaTypeError."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps({"streams": []}),
            stderr="",
        )
        with pytest.raises(UnsupportedMediaTypeError, match="missing streams"):
            run_ffprobe("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_subprocess_called_with_correct_args(self, mock_isfile, mock_run):
        """Verify ffprobe is called with expected arguments."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(SAMPLE_OUTPUT),
            stderr="",
        )
        run_ffprobe("/path/to/video.mp4")
        args = mock_run.call_args[0][0]
        assert args[0] == "ffprobe"
        assert "-v" in args
        assert "quiet" in args
        assert "-print_format" in args
        assert "json" in args
        assert "-show_format" in args
        assert "-show_streams" in args
        assert "/path/to/video.mp4" in args

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_no_such_file_in_stderr(self, mock_isfile, mock_run):
        """'No such file' in stderr raises FileNotFoundError."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="No such file or directory",
        )
        with pytest.raises(AnalyzerFileNotFoundError):
            run_ffprobe("/path/to/video.mp4")

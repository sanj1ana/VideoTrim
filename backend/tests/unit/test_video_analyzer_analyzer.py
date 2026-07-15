"""Unit tests for the Video Analyzer top-level analyzer module.

Tests cover:
- analyze_video: full pipeline with mocked ffprobe
- Error propagation from ffprobe and parser modules
- VideoMetadata construction from parsed data
"""

import json
from unittest.mock import MagicMock, patch

import pytest

from src.frame_planner.models import VideoMetadata
from src.video_analyzer.analyzer import analyze_video
from src.video_analyzer.errors import (
    CorruptedMediaError,
    FFprobeError,
    InvalidMetadataError,
)
from src.video_analyzer.errors import (
    FileNotFoundError as AnalyzerFileNotFoundError,
)

SAMPLE_FFPROBE_OUTPUT = {
    "streams": [
        {
            "index": 0,
            "codec_name": "h264",
            "codec_type": "video",
            "width": 1920,
            "height": 1080,
            "pix_fmt": "yuv420p",
            "r_frame_rate": "30/1",
            "avg_frame_rate": "30/1",
            "duration": "10.0",
        },
    ],
    "format": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "duration": "10.0",
        "tags": {},
    },
}


class TestAnalyzeVideo:
    """Tests for analyze_video function."""

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_returns_video_metadata(self, mock_isfile, mock_run):
        """analyze_video returns a VideoMetadata instance."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(SAMPLE_FFPROBE_OUTPUT),
            stderr="",
        )
        result = analyze_video("/path/to/video.mp4")

        assert isinstance(result, VideoMetadata)
        assert result.total_frames == 300
        assert result.frame_rate == 30.0
        assert result.duration_seconds == 10.0
        assert result.width == 1920
        assert result.height == 1080
        assert result.codec == "h264"
        assert result.format == "mov,mp4,m4a,3gp,3g2,mj2"

    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=False)
    def test_file_not_found_propagates(self, mock_isfile):
        """FileNotFoundError propagates from ffprobe module."""
        with pytest.raises(AnalyzerFileNotFoundError):
            analyze_video("/nonexistent/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_corrupted_media_propagates(self, mock_isfile, mock_run):
        """CorruptedMediaError propagates from ffprobe module."""
        mock_run.return_value = MagicMock(
            returncode=1,
            stdout="",
            stderr="Invalid data found when processing input",
        )
        with pytest.raises(CorruptedMediaError):
            analyze_video("/path/to/corrupted.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_ffprobe_not_found_propagates(self, mock_isfile, mock_run):
        """FFprobeError propagates when ffprobe is not on PATH."""
        mock_run.side_effect = OSError(2, "No such file or directory")
        with pytest.raises(FFprobeError, match="not found"):
            analyze_video("/path/to/video.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_invalid_metadata_propagates(self, mock_isfile, mock_run):
        """InvalidMetadataError propagates when video stream is missing."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(
                {
                    "streams": [{"codec_type": "audio", "codec_name": "aac"}],
                    "format": {"format_name": "mp4"},
                }
            ),
            stderr="",
        )
        with pytest.raises(InvalidMetadataError, match="no video stream"):
            analyze_video("/path/to/audio_only.mp4")

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_metadata_fields_populated(self, mock_isfile, mock_run):
        """All VideoMetadata fields are populated correctly."""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(SAMPLE_FFPROBE_OUTPUT),
            stderr="",
        )
        result = analyze_video("/path/to/video.mp4")

        # Verify all required fields
        assert result.total_frames > 0
        assert result.frame_rate > 0
        assert result.duration_seconds > 0
        assert result.width > 0
        assert result.height > 0
        assert len(result.codec) > 0
        assert len(result.format) > 0

    @patch("src.video_analyzer.ffprobe.subprocess.run")
    @patch("src.video_analyzer.ffprobe.os.path.isfile", return_value=True)
    def test_ntsc_video_metadata(self, mock_isfile, mock_run):
        """NTSC video with fractional frame rate parses correctly."""
        ntsc_output = {
            "streams": [
                {
                    "codec_name": "hevc",
                    "codec_type": "video",
                    "width": 3840,
                    "height": 2160,
                    "pix_fmt": "yuv420p10le",
                    "r_frame_rate": "30000/1001",
                    "duration": "5.033367",
                },
            ],
            "format": {
                "format_name": "matroska,webm",
                "duration": "5.033367",
                "tags": {},
            },
        }
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps(ntsc_output),
            stderr="",
        )
        result = analyze_video("/path/to/ntsc_video.mkv")

        assert abs(result.frame_rate - 29.97) < 0.01
        assert result.width == 3840
        assert result.height == 2160
        assert result.codec == "hevc"

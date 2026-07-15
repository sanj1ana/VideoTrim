"""Unit tests for the Video Analyzer parser module.

Tests cover:
- parse_video_metadata: normal ffprobe output
- _find_video_stream: stream selection
- _parse_frame_rate: fraction and integer parsing
- _parse_duration: duration extraction
- _calculate_total_frames: frame count calculation
- _fraction_to_float: fraction string parsing
- _parse_duration_string: HH:MM:SS.mmm parsing
- Error handling for invalid/incomplete data
"""

import pytest

from src.video_analyzer.errors import InvalidMetadataError
from src.video_analyzer.parser import (
    _calculate_total_frames,
    _find_video_stream,
    _fraction_to_float,
    _parse_duration,
    _parse_duration_string,
    _parse_frame_rate,
    parse_video_metadata,
)

# ── Sample ffprobe output ──────────────────────────────────────────────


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
        {
            "index": 1,
            "codec_name": "aac",
            "codec_type": "audio",
        },
    ],
    "format": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "duration": "10.0",
        "tags": {},
    },
}

SAMPLE_FFPROBE_NTSC = {
    "streams": [
        {
            "index": 0,
            "codec_name": "hevc",
            "codec_type": "video",
            "width": 3840,
            "height": 2160,
            "pix_fmt": "yuv420p10le",
            "r_frame_rate": "30000/1001",
            "avg_frame_rate": "30000/1001",
            "duration": "5.033367",
        },
    ],
    "format": {
        "format_name": "matroska,webm",
        "duration": "5.033367",
        "tags": {},
    },
}

SAMPLE_FFPROBE_NO_DURATION_STREAM = {
    "streams": [
        {
            "index": 0,
            "codec_name": "vp9",
            "codec_type": "video",
            "width": 1280,
            "height": 720,
            "pix_fmt": "yuv420p",
            "r_frame_rate": "24/1",
        },
    ],
    "format": {
        "format_name": "matroska,webm",
        "duration": "60.0",
        "tags": {},
    },
}


# ── parse_video_metadata ─────────────────────────────────────────────


class TestParseVideoMetadata:
    """Tests for the top-level parse_video_metadata function."""

    def test_basic_output(self):
        """Parse standard ffprobe output."""
        result = parse_video_metadata(SAMPLE_FFPROBE_OUTPUT)
        assert result["total_frames"] == 300
        assert result["frame_rate"] == 30.0
        assert result["duration_seconds"] == 10.0
        assert result["width"] == 1920
        assert result["height"] == 1080
        assert result["codec"] == "h264"
        assert result["pixel_format"] == "yuv420p"
        assert result["container_format"] == "mov,mp4,m4a,3gp,3g2,mj2"

    def test_ntsc_frame_rate(self):
        """Parse NTSC fractional frame rate (30000/1001)."""
        result = parse_video_metadata(SAMPLE_FFPROBE_NTSC)
        assert abs(result["frame_rate"] - 29.97) < 0.01
        assert result["width"] == 3840
        assert result["height"] == 2160
        assert result["codec"] == "hevc"
        assert result["pixel_format"] == "yuv420p10le"

    def test_duration_from_format_fallback(self):
        """Fall back to format duration when stream has no duration."""
        result = parse_video_metadata(SAMPLE_FFPROBE_NO_DURATION_STREAM)
        assert result["duration_seconds"] == 60.0
        assert result["frame_rate"] == 24.0
        assert result["total_frames"] == 1440

    def test_no_video_stream_raises(self):
        """Missing video stream raises InvalidMetadataError."""
        data = {
            "streams": [{"index": 0, "codec_name": "aac", "codec_type": "audio"}],
            "format": {"format_name": "mp4"},
        }
        with pytest.raises(InvalidMetadataError, match="no video stream"):
            parse_video_metadata(data)

    def test_empty_streams_raises(self):
        """Empty streams list raises InvalidMetadataError."""
        data = {"streams": [], "format": {"format_name": "mp4"}}
        with pytest.raises(InvalidMetadataError, match="no video stream"):
            parse_video_metadata(data)

    def test_missing_codec_name_raises(self):
        """Missing codec_name raises InvalidMetadataError."""
        data = {
            "streams": [
                {
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "30/1",
                    "duration": "10.0",
                }
            ],
            "format": {"format_name": "mp4", "duration": "10.0"},
        }
        with pytest.raises(InvalidMetadataError, match="codec"):
            parse_video_metadata(data)

    def test_missing_width_raises(self):
        """Missing width raises InvalidMetadataError."""
        data = {
            "streams": [
                {
                    "codec_name": "h264",
                    "codec_type": "video",
                    "height": 1080,
                    "r_frame_rate": "30/1",
                    "duration": "10.0",
                }
            ],
            "format": {"format_name": "mp4", "duration": "10.0"},
        }
        with pytest.raises(InvalidMetadataError, match="width"):
            parse_video_metadata(data)

    def test_zero_duration_raises(self):
        """Zero duration raises InvalidMetadataError."""
        data = {
            "streams": [
                {
                    "codec_name": "h264",
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "30/1",
                    "duration": "0",
                }
            ],
            "format": {"format_name": "mp4", "duration": "0"},
        }
        with pytest.raises(InvalidMetadataError, match="duration"):
            parse_video_metadata(data)

    def test_missing_frame_rate_raises(self):
        """Missing frame rate raises InvalidMetadataError."""
        data = {
            "streams": [
                {
                    "codec_name": "h264",
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "duration": "10.0",
                }
            ],
            "format": {"format_name": "mp4", "duration": "10.0"},
        }
        with pytest.raises(InvalidMetadataError, match="frame_rate"):
            parse_video_metadata(data)

    def test_total_frames_at_least_one(self):
        """Total frames is at least 1 even for very short videos."""
        data = {
            "streams": [
                {
                    "codec_name": "h264",
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "1/1",
                    "duration": "0.1",
                }
            ],
            "format": {"format_name": "mp4", "duration": "0.1"},
        }
        result = parse_video_metadata(data)
        assert result["total_frames"] >= 1

    def test_unknown_pixel_format_defaults(self):
        """Missing pixel_format defaults to 'unknown'."""
        data = {
            "streams": [
                {
                    "codec_name": "h264",
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "30/1",
                    "duration": "10.0",
                }
            ],
            "format": {"format_name": "mp4", "duration": "10.0"},
        }
        result = parse_video_metadata(data)
        assert result["pixel_format"] == "unknown"


# ── _find_video_stream ────────────────────────────────────────────────


class TestFindVideoStream:
    """Tests for _find_video_stream helper."""

    def test_finds_video_stream(self):
        """Returns the first video stream."""
        streams = [
            {"codec_type": "audio"},
            {"codec_type": "video", "codec_name": "h264"},
        ]
        result = _find_video_stream(streams)
        assert result is not None
        assert result["codec_name"] == "h264"

    def test_no_video_stream(self):
        """Returns None when no video stream exists."""
        streams = [{"codec_type": "audio"}]
        assert _find_video_stream(streams) is None

    def test_empty_streams(self):
        """Returns None for empty list."""
        assert _find_video_stream([]) is None


# ── _parse_frame_rate ─────────────────────────────────────────────────


class TestParseFrameRate:
    """Tests for _parse_frame_rate helper."""

    def test_integer_frame_rate(self):
        """Parse integer frame rate string."""
        stream = {"r_frame_rate": "30/1"}
        fmt = {}
        assert _parse_frame_rate(stream, fmt) == 30.0

    def test_fractional_frame_rate(self):
        """Parse fractional frame rate (NTSC)."""
        stream = {"r_frame_rate": "30000/1001"}
        fmt = {}
        result = _parse_frame_rate(stream, fmt)
        assert abs(result - 29.97002997) < 0.0001

    def test_avg_frame_rate_fallback(self):
        """Fall back to avg_frame_rate."""
        stream = {"avg_frame_rate": "25/1"}
        fmt = {}
        assert _parse_frame_rate(stream, fmt) == 25.0

    def test_format_tags_fallback(self):
        """Fall back to format tags."""
        stream = {}
        fmt = {"tags": {"frame_rate": "24"}}
        assert _parse_frame_rate(stream, fmt) == 24.0

    def test_no_frame_rate_raises(self):
        """Missing frame rate raises InvalidMetadataError."""
        stream = {}
        fmt = {"tags": {}}
        with pytest.raises(InvalidMetadataError, match="frame_rate"):
            _parse_frame_rate(stream, fmt)

    def test_zero_frame_rate_raises(self):
        """Zero frame rate raises InvalidMetadataError."""
        stream = {"r_frame_rate": "0/1"}
        fmt = {}
        with pytest.raises(InvalidMetadataError, match="frame_rate"):
            _parse_frame_rate(stream, fmt)


# ── _parse_duration ──────────────────────────────────────────────────


class TestParseDuration:
    """Tests for _parse_duration helper."""

    def test_stream_duration(self):
        """Parse duration from stream."""
        stream = {"duration": "10.5"}
        fmt = {}
        assert _parse_duration(stream, fmt) == 10.5

    def test_format_duration_fallback(self):
        """Fall back to format duration."""
        stream = {}
        fmt = {"duration": "60.0"}
        assert _parse_duration(stream, fmt) == 60.0

    def test_format_tags_duration(self):
        """Fall back to format tags duration."""
        stream = {}
        fmt = {"tags": {"DURATION": "00:01:30.000"}}
        result = _parse_duration(stream, fmt)
        assert abs(result - 90.0) < 0.01

    def test_no_duration_raises(self):
        """Missing duration raises InvalidMetadataError."""
        stream = {}
        fmt = {"tags": {}}
        with pytest.raises(InvalidMetadataError, match="duration"):
            _parse_duration(stream, fmt)

    def test_negative_duration_raises(self):
        """Negative duration raises InvalidMetadataError."""
        stream = {"duration": "-5.0"}
        fmt = {"duration": "-5.0"}
        with pytest.raises(InvalidMetadataError, match="duration"):
            _parse_duration(stream, fmt)

    def test_zero_duration_raises(self):
        """Zero duration raises InvalidMetadataError."""
        stream = {"duration": "0"}
        fmt = {"duration": "0"}
        with pytest.raises(InvalidMetadataError, match="duration"):
            _parse_duration(stream, fmt)


# ── _calculate_total_frames ──────────────────────────────────────────


class TestCalculateTotalFrames:
    """Tests for _calculate_total_frames helper."""

    def test_basic_calculation(self):
        """10 seconds × 30 fps = 300 frames."""
        assert _calculate_total_frames(10.0, 30.0) == 300

    def test_ceiling_behavior(self):
        """5.033s × 29.97fps ≈ 151 frames (ceiling)."""
        result = _calculate_total_frames(5.033367, 29.97002997)
        assert result == 151

    def test_minimum_one_frame(self):
        """Very short video still gets at least 1 frame."""
        assert _calculate_total_frames(0.001, 30.0) == 1

    def test_negative_duration_raises(self):
        with pytest.raises(InvalidMetadataError, match="duration"):
            _calculate_total_frames(-1.0, 30.0)

    def test_zero_duration_raises(self):
        with pytest.raises(InvalidMetadataError, match="duration"):
            _calculate_total_frames(0.0, 30.0)

    def test_negative_frame_rate_raises(self):
        with pytest.raises(InvalidMetadataError, match="frame_rate"):
            _calculate_total_frames(10.0, -30.0)

    def test_zero_frame_rate_raises(self):
        with pytest.raises(InvalidMetadataError, match="frame_rate"):
            _calculate_total_frames(10.0, 0.0)


# ── _fraction_to_float ───────────────────────────────────────────────


class TestFractionToFloat:
    """Tests for _fraction_to_float helper."""

    def test_simple_fraction(self):
        assert _fraction_to_float("30/1") == 30.0

    def test_ntsc_fraction(self):
        result = _fraction_to_float("30000/1001")
        assert abs(result - 29.97002997) < 0.0001

    def test_integer_string(self):
        assert _fraction_to_float("24") == 24.0

    def test_float_string(self):
        assert _fraction_to_float("29.97") == 29.97

    def test_integer_value(self):
        assert _fraction_to_float(30) == 30.0

    def test_float_value(self):
        assert _fraction_to_float(29.97) == 29.97

    def test_zero_denominator(self):
        assert _fraction_to_float("30/0") is None

    def test_invalid_string(self):
        assert _fraction_to_float("not_a_number") is None

    def test_none_input(self):
        assert _fraction_to_float(None) is None

    def test_empty_string(self):
        assert _fraction_to_float("") is None


# ── _parse_duration_string ───────────────────────────────────────────


class TestParseDurationString:
    """Tests for _parse_duration_string helper."""

    def test_hh_mm_ss(self):
        assert _parse_duration_string("01:30:00") == 5400.0

    def test_mm_ss_ms(self):
        result = _parse_duration_string("00:01:30.500")
        assert abs(result - 90.5) < 0.01

    def test_seconds_only(self):
        assert _parse_duration_string("45.5") == 45.5

    def test_invalid_string(self):
        assert _parse_duration_string("not_a_duration") is None

    def test_empty_string(self):
        assert _parse_duration_string("") is None

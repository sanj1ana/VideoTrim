"""Unit tests for Video Analyzer error classes.

Tests cover:
- Error message formatting
- Error attributes
- Exception hierarchy
"""

from src.video_analyzer.errors import (
    AnalyzerError,
    CorruptedMediaError,
    FFprobeError,
    FileNotFoundError,
    InvalidMetadataError,
    UnsupportedMediaTypeError,
)


class TestAnalyzerError:
    """Tests for the base AnalyzerError class."""

    def test_message_format(self):
        """Error message includes 'AnalyzerError:' prefix."""
        err = AnalyzerError("something went wrong")
        assert "AnalyzerError:" in str(err)
        assert "something went wrong" in str(err)

    def test_is_exception(self):
        """AnalyzerError is an Exception subclass."""
        assert issubclass(AnalyzerError, Exception)


class TestFileNotFoundError:
    """Tests for FileNotFoundError."""

    def test_message_includes_path(self):
        err = FileNotFoundError("/path/to/video.mp4")
        assert "/path/to/video.mp4" in str(err)
        assert "not found" in str(err).lower()

    def test_path_attribute(self):
        err = FileNotFoundError("/path/to/video.mp4")
        assert err.path == "/path/to/video.mp4"

    def test_inherits_analyzer_error(self):
        assert issubclass(FileNotFoundError, AnalyzerError)


class TestUnsupportedMediaTypeError:
    """Tests for UnsupportedMediaTypeError."""

    def test_message_includes_path(self):
        err = UnsupportedMediaTypeError("/path/to/file.txt")
        assert "/path/to/file.txt" in str(err)

    def test_message_includes_detail(self):
        err = UnsupportedMediaTypeError("/path/to/file.txt", "no video stream")
        assert "no video stream" in str(err)

    def test_path_attribute(self):
        err = UnsupportedMediaTypeError("/path/to/file.txt")
        assert err.path == "/path/to/file.txt"

    def test_inherits_analyzer_error(self):
        assert issubclass(UnsupportedMediaTypeError, AnalyzerError)


class TestCorruptedMediaError:
    """Tests for CorruptedMediaError."""

    def test_message_includes_path(self):
        err = CorruptedMediaError("/path/to/corrupted.mp4")
        assert "/path/to/corrupted.mp4" in str(err)

    def test_message_includes_detail(self):
        err = CorruptedMediaError("/path/to/corrupted.mp4", "invalid data")
        assert "invalid data" in str(err)

    def test_path_attribute(self):
        err = CorruptedMediaError("/path/to/corrupted.mp4")
        assert err.path == "/path/to/corrupted.mp4"

    def test_inherits_analyzer_error(self):
        assert issubclass(CorruptedMediaError, AnalyzerError)


class TestFFprobeError:
    """Tests for FFprobeError."""

    def test_message_includes_detail(self):
        err = FFprobeError("timed out")
        assert "timed out" in str(err)
        assert "ffprobe" in str(err).lower()

    def test_inherits_analyzer_error(self):
        assert issubclass(FFprobeError, AnalyzerError)


class TestInvalidMetadataError:
    """Tests for InvalidMetadataError."""

    def test_message_includes_field(self):
        err = InvalidMetadataError("frame_rate")
        assert "frame_rate" in str(err)

    def test_message_includes_detail(self):
        err = InvalidMetadataError("duration", "zero duration")
        assert "zero duration" in str(err)

    def test_field_attribute(self):
        err = InvalidMetadataError("codec")
        assert err.field == "codec"

    def test_inherits_analyzer_error(self):
        assert issubclass(InvalidMetadataError, AnalyzerError)

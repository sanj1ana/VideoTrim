"""Video Analyzer module — extracts video metadata from media files.

This module uses ffprobe to extract video metadata and constructs
the existing ``VideoMetadata`` domain model.  It never modifies
video files and never executes the Frame Planner.

Public API:
    analyze_video(file_path) -> VideoMetadata

Domain exceptions:
    AnalyzerError, FileNotFoundError, UnsupportedMediaTypeError,
    CorruptedMediaError, FFprobeError, InvalidMetadataError
"""

from .analyzer import analyze_video
from .errors import (
    AnalyzerError,
    CorruptedMediaError,
    FFprobeError,
    FileNotFoundError,
    InvalidMetadataError,
    UnsupportedMediaTypeError,
)

__all__ = [
    "AnalyzerError",
    "CorruptedMediaError",
    "FFprobeError",
    "FileNotFoundError",
    "InvalidMetadataError",
    "UnsupportedMediaTypeError",
    "analyze_video",
]

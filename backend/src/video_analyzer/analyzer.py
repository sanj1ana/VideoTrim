"""Video Analyzer — top-level entry point.

Coordinates ffprobe execution and metadata parsing to produce a
``VideoMetadata`` domain object.  This module contains NO ffprobe
logic and NO parsing logic — it delegates to the appropriate modules.

The analyzer:
- Calls ffprobe (via ffprobe module)
- Parses raw output (via parser module)
- Constructs VideoMetadata (existing domain model)
- Never modifies video files
- Never executes Frame Planner
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .ffprobe import run_ffprobe
from .parser import parse_video_metadata

if TYPE_CHECKING:
    from src.frame_planner.models import VideoMetadata


def analyze_video(file_path: str) -> VideoMetadata:
    """Extract video metadata from a media file.

    Calls ffprobe to get raw media info, parses it into structured
    fields, and constructs a ``VideoMetadata`` domain object.

    Args:
        file_path: Path to the video file.

    Returns:
        A ``VideoMetadata`` instance with all fields populated.

    Raises:
        FileNotFoundError: If the file does not exist.
        UnsupportedMediaTypeError: If ffprobe cannot identify the file.
        CorruptedMediaError: If the file is corrupted.
        FFprobeError: If ffprobe execution fails.
        InvalidMetadataError: If extracted metadata is incomplete.
    """
    # Import here to avoid circular dependency at module level
    from src.frame_planner.models import VideoMetadata

    raw_data = run_ffprobe(file_path)
    fields = parse_video_metadata(raw_data)

    return VideoMetadata(
        total_frames=fields["total_frames"],
        frame_rate=fields["frame_rate"],
        duration_seconds=fields["duration_seconds"],
        width=fields["width"],
        height=fields["height"],
        codec=fields["codec"],
        format=fields["container_format"],
    )

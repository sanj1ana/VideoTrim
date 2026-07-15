"""Parse ffprobe JSON output into VideoMetadata.

This module is responsible ONLY for parsing raw ffprobe output into
the existing VideoMetadata domain model.  It does NOT call ffprobe —
that is the ffprobe module's job.

Supported metadata:
- total_frames (calculated from duration × frame_rate)
- frame_rate
- duration_seconds
- width
- height
- codec (video codec name)
- pixel_format
- container_format
"""

from __future__ import annotations

import math
from typing import Any

from .errors import InvalidMetadataError


def parse_video_metadata(data: dict[str, Any]) -> dict[str, Any]:
    """Extract video metadata fields from ffprobe JSON output.

    Args:
        data: Parsed JSON dict from ffprobe with 'streams' and 'format'.

    Returns:
        Dict with keys: total_frames, frame_rate, duration_seconds,
        width, height, codec, pixel_format, container_format.

    Raises:
        InvalidMetadataError: If required fields are missing or invalid.
    """
    streams = data.get("streams", [])
    fmt = data.get("format", {})

    video_stream = _find_video_stream(streams)
    if video_stream is None:
        raise InvalidMetadataError("video_stream", "no video stream found")

    # Extract frame rate (may be a fraction like "30000/1001")
    frame_rate = _parse_frame_rate(video_stream, fmt)

    # Extract duration
    duration_seconds = _parse_duration(video_stream, fmt)

    # Extract dimensions
    width = _get_int(video_stream, "width", "width")
    height = _get_int(video_stream, "height", "height")

    # Extract codec
    codec = video_stream.get("codec_name")
    if not codec:
        raise InvalidMetadataError("codec", "codec_name not found in video stream")

    # Extract pixel format
    pixel_format = video_stream.get("pix_fmt", "unknown")

    # Extract container format
    container_format = fmt.get("format_name", "unknown")

    # Calculate total frames
    total_frames = _calculate_total_frames(duration_seconds, frame_rate)

    return {
        "total_frames": total_frames,
        "frame_rate": frame_rate,
        "duration_seconds": duration_seconds,
        "width": width,
        "height": height,
        "codec": codec,
        "pixel_format": pixel_format,
        "container_format": container_format,
    }


def _find_video_stream(streams: list) -> dict[str, Any] | None:
    """Find the first video stream in the streams list."""
    for stream in streams:
        if stream.get("codec_type") == "video":
            return stream
    return None


def _parse_frame_rate(
    video_stream: dict[str, Any],
    fmt: dict[str, Any],
) -> float:
    """Parse frame rate from stream or format.

    Frame rate may be in 'r_frame_rate' (e.g., '30000/1001') or
    'avg_frame_rate'. Falls back to format tags if not in stream.
    """
    # Try r_frame_rate first (most reliable for constant frame rate)
    r_frame_rate = video_stream.get("r_frame_rate")
    if r_frame_rate:
        rate = _fraction_to_float(r_frame_rate)
        if rate is not None and rate > 0:
            return rate

    # Try avg_frame_rate
    avg_frame_rate = video_stream.get("avg_frame_rate")
    if avg_frame_rate:
        rate = _fraction_to_float(avg_frame_rate)
        if rate is not None and rate > 0:
            return rate

    # Try format tags
    tags = fmt.get("tags", {})
    if isinstance(tags, dict):
        for key in ("frame_rate", "fps"):
            if key in tags:
                rate = _fraction_to_float(tags[key])
                if rate is not None and rate > 0:
                    return rate

    raise InvalidMetadataError("frame_rate", "could not determine frame rate")


def _parse_duration(
    video_stream: dict[str, Any],
    fmt: dict[str, Any],
) -> float:
    """Parse duration in seconds from stream or format."""
    # Try stream duration first
    duration = video_stream.get("duration")
    if duration is not None:
        try:
            d = float(duration)
            if d > 0:
                return d
        except (ValueError, TypeError):
            pass

    # Try format duration
    duration = fmt.get("duration")
    if duration is not None:
        try:
            d = float(duration)
            if d > 0:
                return d
        except (ValueError, TypeError):
            pass

    # Try format tags
    tags = fmt.get("tags", {})
    if isinstance(tags, dict):
        duration_str = tags.get("duration") or tags.get("DURATION")
        if duration_str:
            d = _parse_duration_string(duration_str)
            if d is not None and d > 0:
                return d

    raise InvalidMetadataError("duration", "could not determine duration")


def _calculate_total_frames(duration_seconds: float, frame_rate: float) -> int:
    """Calculate total frames from duration and frame rate.

    Uses ceiling to ensure we don't undercount frames.
    """
    if duration_seconds <= 0:
        raise InvalidMetadataError(
            "duration", f"duration must be positive, got {duration_seconds}"
        )
    if frame_rate <= 0:
        raise InvalidMetadataError(
            "frame_rate", f"frame_rate must be positive, got {frame_rate}"
        )
    return max(1, math.ceil(duration_seconds * frame_rate))


def _get_int(
    data: dict[str, Any],
    key: str,
    field_name: str,
) -> int:
    """Extract an integer value from the data dict."""
    value = data.get(key)
    if value is None:
        raise InvalidMetadataError(field_name, f"{key} not found")
    try:
        return int(value)
    except (ValueError, TypeError) as err:
        raise InvalidMetadataError(
            field_name, f"{key} is not a valid integer: {value}"
        ) from err


def _fraction_to_float(value: str | int | float) -> float | None:
    """Convert a fraction string like '30000/1001' to float.

    Returns None if conversion fails.
    """
    if isinstance(value, (int, float)):
        return float(value)

    if not isinstance(value, str):
        return None

    value = value.strip()
    if "/" in value:
        parts = value.split("/")
        if len(parts) == 2:
            try:
                num = float(parts[0])
                den = float(parts[1])
                if den == 0:
                    return None
                return num / den
            except (ValueError, TypeError):
                return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _parse_duration_string(duration_str: str) -> float | None:
    """Parse duration string in HH:MM:SS.mmm format.

    Returns None if parsing fails.
    """
    try:
        parts = duration_str.split(":")
        if len(parts) == 3:
            hours = float(parts[0])
            minutes = float(parts[1])
            seconds = float(parts[2])
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 1:
            return float(parts[0])
    except (ValueError, TypeError):
        pass
    return None

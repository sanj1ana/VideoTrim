"""FFmpeg command builder.

Builds FFmpeg command-line arguments and filter graph expressions
from a ``FrameRemovalPlan``.  Pure functions — no I/O, no side effects.
"""

from __future__ import annotations


def build_select_filter(frames_to_remove: list[int]) -> str:
    """Build FFmpeg select filter expression for frame removal.

    The filter keeps all frames whose index is NOT in the removal set.
    Uses the ``n`` frame counter variable in the select filter.

    Args:
        frames_to_remove: Sorted list of frame indices to remove.

    Returns:
        Select filter expression string.

    Raises:
        ValueError: If frames_to_remove is empty.
    """
    if not frames_to_remove:
        raise ValueError("frames_to_remove must not be empty")

    terms = [f"eq(n\\,{f})" for f in frames_to_remove]
    return f"select='not({'+'.join(terms)})'"


def build_ffmpeg_command(
    input_path: str,
    output_path: str,
    select_filter: str,
) -> list[str]:
    """Build the complete FFmpeg command-line arguments.

    Args:
        input_path: Path to the input video file.
        output_path: Path for the output video file.
        select_filter: Select filter expression from build_select_filter.

    Returns:
        List of command-line arguments for subprocess.run.
    """
    filter_graph = f"{select_filter},setpts=N/FRAME_RATE/TB"

    return [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-i",
        input_path,
        "-filter_complex",
        f"[0:v]{filter_graph}[out]",
        "-map",
        "[out]",
        "-c:a",
        "copy",
        output_path,
    ]

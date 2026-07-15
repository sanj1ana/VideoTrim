"""Low-level ffprobe subprocess wrapper.

This module is responsible ONLY for calling ffprobe and returning
its raw JSON output.  It does NOT parse metadata — that is the
parser module's job.

Design:
- Calls `ffprobe -v quiet -print_format json -show_format -show_streams`
- Returns raw dict from JSON output
- Raises domain exceptions on failure
- Platform independent (uses subprocess)
"""

from __future__ import annotations

import json
import os
import subprocess
from typing import Any

from .errors import (
    CorruptedMediaError,
    FFprobeError,
    UnsupportedMediaTypeError,
)
from .errors import (
    FileNotFoundError as AnalyzerFileNotFoundError,
)


def run_ffprobe(file_path: str) -> dict[str, Any]:
    """Execute ffprobe and return parsed JSON output.

    Args:
        file_path: Path to the video file.

    Returns:
        Parsed JSON dict from ffprobe output containing 'streams'
        and 'format' keys.

    Raises:
        FileNotFoundError: If the file does not exist.
        UnsupportedMediaTypeError: If ffprobe cannot identify the file.
        CorruptedMediaError: If the file is corrupted.
        FFprobeError: If ffprobe execution fails for any other reason.
    """
    if not os.path.isfile(file_path):
        raise AnalyzerFileNotFoundError(file_path)

    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                file_path,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.CalledProcessError as err:
        raise FFprobeError("ffprobe not found on PATH") from err
    except subprocess.TimeoutExpired as err:
        raise FFprobeError("ffprobe timed out after 30 seconds") from err
    except OSError as exc:
        # Catch builtin FileNotFoundError (ffprobe binary missing)
        if isinstance(exc, FileNotFoundError):
            raise FFprobeError("ffprobe not found on PATH") from exc
        raise FFprobeError(f"subprocess error: {exc}") from exc

    if result.returncode != 0:
        stderr = result.stderr.strip()
        if "Invalid data found" in stderr or "Invalid argument" in stderr:
            raise CorruptedMediaError(file_path, stderr)
        if "No such file" in stderr:
            raise AnalyzerFileNotFoundError(file_path)
        raise UnsupportedMediaTypeError(file_path, stderr)

    stdout = result.stdout.strip()
    if not stdout:
        raise UnsupportedMediaTypeError(file_path, "ffprobe returned empty output")

    try:
        data: dict[str, Any] = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise CorruptedMediaError(
            file_path, f"invalid JSON from ffprobe: {exc}"
        ) from exc

    if "streams" not in data or "format" not in data:
        raise UnsupportedMediaTypeError(
            file_path, "missing streams or format in output"
        )

    return data

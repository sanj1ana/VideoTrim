"""Progress reporting for the Video Service.

Provides a callback-based progress reporter that is independent
from any UI framework.  No console printing, no CLI code.
"""

from __future__ import annotations

from collections.abc import Callable

from .models import ProcessingStatus, ProgressEvent

# Type alias for the progress callback function.
ProgressCallback = Callable[[ProgressEvent], None]


def emit_progress(
    callback: ProgressCallback | None,
    status: ProcessingStatus,
    message: str,
) -> None:
    """Emit a progress event to the callback if provided.

    Args:
        callback: Optional callback function to receive progress events.
        status: Current processing status.
        message: Human-readable progress message.
    """
    if callback is not None:
        callback(ProgressEvent(status=status, message=message))

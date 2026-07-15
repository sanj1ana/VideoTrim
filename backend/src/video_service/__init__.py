"""Video Service module — orchestrates the video processing pipeline.

Coordinates the Video Analyzer, Frame Planner, and FFmpeg Executor
into a single ``process_video`` call.  Contains NO planning
algorithms, NO FFmpeg logic, and NO metadata parsing.

Public API:
    process_video(input_path, output_path, removal_percentage, ...)

Models:
    ProcessingStatus, ProgressEvent, ProcessingResult

Errors:
    ServiceError, AnalyzerServiceError, PlannerServiceError,
    ExecutorServiceError, InvalidRequestError

Progress:
    ProgressCallback (type alias)
"""

from .errors import (
    AnalyzerServiceError,
    ExecutorServiceError,
    InvalidRequestError,
    PlannerServiceError,
    ServiceError,
)
from .models import ProcessingResult, ProcessingStatus, ProgressEvent
from .progress import ProgressCallback
from .service import process_video

__all__ = [
    "AnalyzerServiceError",
    "ExecutorServiceError",
    "InvalidRequestError",
    "PlannerServiceError",
    "ProcessingResult",
    "ProcessingStatus",
    "ProgressCallback",
    "ProgressEvent",
    "ServiceError",
    "process_video",
]

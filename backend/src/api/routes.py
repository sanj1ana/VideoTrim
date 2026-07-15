"""API routes for the Video Trimmer REST API.

All endpoints are thin wrappers that forward requests to the
video_service layer. No business logic lives here.
"""

from __future__ import annotations

from fastapi import APIRouter

from src.video_service import process_video

from .schemas import (
    HealthResponse,
    ProcessRequest,
    ProcessResponse,
    VersionResponse,
)

router = APIRouter()

# Application version — single source of truth.
_VERSION = "0.1.0"


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check endpoint.

    Returns:
        HealthResponse with status "ok".
    """
    return HealthResponse(status="ok")


@router.get("/version", response_model=VersionResponse)
async def version() -> VersionResponse:
    """Application version endpoint.

    Returns:
        VersionResponse with the current version string.
    """
    return VersionResponse(version=_VERSION)


@router.post("/process", response_model=ProcessResponse)
async def process(request: ProcessRequest) -> ProcessResponse:
    """Process a video file by removing frames.

    Forwards the request to video_service.process_video and
    maps the result to a ProcessResponse.

    Args:
        request: Validated process request body.

    Returns:
        ProcessResponse with processing results.

    Raises:
        InvalidRequestError: If request parameters are invalid.
        AnalyzerServiceError: If video analysis fails.
        PlannerServiceError: If frame planning fails.
        ExecutorServiceError: If FFmpeg execution fails.
    """
    result = process_video(
        input_path=request.input_path,
        output_path=request.output_path,
        removal_percentage=request.removal_percentage,
        strategy=request.strategy,
        seed=request.seed,
        block_size=request.block_size,
        min_gap=request.min_gap,
    )

    return ProcessResponse(
        input_path=result.input_path,
        output_path=result.output_path,
        frames_removed=result.execution_result.frames_removed,
        total_frames=result.execution_result.total_frames,
        actual_percentage=result.plan.actual_percentage,
        strategy_used=result.plan.strategy_used,
        seed_used=result.plan.seed_used,
    )

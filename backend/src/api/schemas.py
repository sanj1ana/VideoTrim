"""Pydantic schemas for the REST API.

Request and response models for API endpoints. These schemas
handle serialization/validation at the API boundary only —
business logic lives in video_service.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ProcessRequest(BaseModel):
    """Request body for POST /process."""

    input_path: str = Field(
        ...,
        min_length=1,
        description="Path to the input video file.",
    )
    output_path: str = Field(
        ...,
        min_length=1,
        description="Path for the output video file.",
    )
    removal_percentage: float = Field(
        ...,
        gt=0.0,
        le=50.0,
        description="Percentage of frames to remove (0.0 < pct <= 50.0).",
    )
    strategy: str = Field(
        default="distributed",
        description="Distribution strategy: distributed, random, or uniform.",
    )
    seed: int | None = Field(
        default=None,
        ge=0,
        description="Random seed for deterministic behavior.",
    )
    block_size: int = Field(
        default=30,
        ge=1,
        description="Base block size in frames.",
    )
    min_gap: int = Field(
        default=1,
        ge=0,
        description="Minimum frames between removals.",
    )


class ProcessResponse(BaseModel):
    """Response body for POST /process."""

    input_path: str
    output_path: str
    frames_removed: int
    total_frames: int
    actual_percentage: float
    strategy_used: str
    seed_used: int


class HealthResponse(BaseModel):
    """Response body for GET /health."""

    status: str


class VersionResponse(BaseModel):
    """Response body for GET /version."""

    version: str


class ErrorResponse(BaseModel):
    """Standard error response body."""

    error: str
    detail: str

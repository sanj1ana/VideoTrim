"""REST API layer for Video Trimmer.

Exposes the video processing pipeline via HTTP endpoints.
Contains NO business logic — only request/response handling.

Public API:
    app: FastAPI application instance
"""

from .main import app

__all__ = ["app"]

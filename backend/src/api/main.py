"""FastAPI application for the Video Trimmer REST API.

Assembles the app from routes and error handlers. No business
logic lives here — only FastAPI configuration.
"""

from __future__ import annotations

from fastapi import FastAPI

from .errors import register_error_handlers
from .routes import router

app = FastAPI(
    title="Video Trimmer API",
    description="REST API for video frame removal processing.",
    version="0.1.0",
)

register_error_handlers(app)
app.include_router(router)

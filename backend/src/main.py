"""
Video Trimmer Backend - Main Entry Point.

This module initializes and runs the FastAPI application.
"""

from src.api import app

__all__ = ["app"]

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

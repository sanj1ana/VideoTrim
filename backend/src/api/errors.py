"""Error handlers for the REST API.

Maps service-level exceptions to HTTP responses. No business
logic lives here — only HTTP status code selection.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.video_service.errors import (
    AnalyzerServiceError,
    ExecutorServiceError,
    InvalidRequestError,
    PlannerServiceError,
    ServiceError,
)


def register_error_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI app.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(InvalidRequestError)
    async def invalid_request_handler(
        request: Request, exc: InvalidRequestError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": "invalid_request", "detail": str(exc)},
        )

    @app.exception_handler(AnalyzerServiceError)
    async def analyzer_error_handler(
        request: Request, exc: AnalyzerServiceError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error": "analyzer_error", "detail": str(exc)},
        )

    @app.exception_handler(PlannerServiceError)
    async def planner_error_handler(
        request: Request, exc: PlannerServiceError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"error": "planner_error", "detail": str(exc)},
        )

    @app.exception_handler(ExecutorServiceError)
    async def executor_error_handler(
        request: Request, exc: ExecutorServiceError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"error": "executor_error", "detail": str(exc)},
        )

    @app.exception_handler(ServiceError)
    async def service_error_handler(
        request: Request, exc: ServiceError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"error": "service_error", "detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_error",
                "detail": "An unexpected error occurred",
            },
        )

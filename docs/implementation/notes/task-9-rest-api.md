# Task 9: REST API — Implementation Notes

## Overview

The REST API layer exposes the video processing pipeline via
FastAPI HTTP endpoints.  Contains NO business logic — only
request/response handling and error mapping.

## Endpoints

| Method | Path | Status | Response |
|--------|------|--------|----------|
| `GET` | `/health` | 200 | `{"status": "ok"}` |
| `GET` | `/version` | 200 | `{"version": "0.1.0"}` |
| `POST` | `/process` | 200 | `ProcessResponse` |
| `POST` | `/process` | 400 | `ErrorResponse` (InvalidRequestError) |
| `POST` | `/process` | 422 | `ErrorResponse` (Analyzer/Planner/Validation) |
| `POST` | `/process` | 500 | `ErrorResponse` (Executor/Unexpected) |

## Request Schema (POST /process)

```json
{
    "input_path": "/path/to/input.mp4",      // required, non-empty
    "output_path": "/path/to/output.mp4",    // required, non-empty
    "removal_percentage": 10.0,              // required, (0.0, 50.0]
    "strategy": "distributed",               // optional, default "distributed"
    "seed": null,                            // optional, >= 0 or null
    "block_size": 30,                        // optional, >= 1
    "min_gap": 1                             // optional, >= 0
}
```

## Response Schema (POST /process)

```json
{
    "input_path": "/path/to/input.mp4",
    "output_path": "/path/to/output.mp4",
    "frames_removed": 90,
    "total_frames": 900,
    "actual_percentage": 10.0,
    "strategy_used": "distributed",
    "seed_used": 42
}
```

## Error Response Schema

```json
{
    "error": "error_code",
    "detail": "Human-readable error description"
}
```

## Error Mapping

| Service Error | HTTP Status | Error Code |
|---------------|-------------|------------|
| `InvalidRequestError` | 400 | `invalid_request` |
| `AnalyzerServiceError` | 422 | `analyzer_error` |
| `PlannerServiceError` | 422 | `planner_error` |
| `ExecutorServiceError` | 500 | `executor_error` |
| `ServiceError` (base) | 500 | `service_error` |
| `Exception` (unexpected) | 500 | `internal_error` |
| Pydantic validation error | 422 | (FastAPI default) |

## Module Responsibilities

| Module | Responsibility |
|--------|---------------|
| `schemas.py` | Pydantic request/response models |
| `errors.py` | Exception → HTTP status mapping |
| `routes.py` | Endpoint definitions (thin wrappers) |
| `main.py` | FastAPI app assembly |

## Architecture

```
Client Request
    │
    ▼
FastAPI (main.py)
    │
    ├─ Pydantic validation (schemas.py)
    │
    ├─ Route handler (routes.py)
    │      └─ Calls video_service.process_video
    │
    └─ Error handler (errors.py)
           └─ Maps service errors → HTTP responses
```

## Design Decisions

1. **API is thin layer**: No business logic. All requests forwarded to `video_service`.
2. **Pydantic schemas**: Request validation at API boundary.
3. **Error handlers**: Registered via `register_error_handlers(app)`.
4. **Single router**: All routes in one `APIRouter`.
5. **Version constant**: Single source of truth in `routes.py`.
6. **Synchronous endpoints**: No async workers or background queues.

## Test Coverage

- Health endpoint: 2 tests
- Version endpoint: 2 tests
- Process endpoint: 9 tests
- Service error mapping: 5 tests
- Error format: 2 tests
- **Total: 22 tests**

## Specification References

- ARCHITECTURE.md: API Layer (FastAPI)
- ADR-002: Backend technology (Python + FastAPI)

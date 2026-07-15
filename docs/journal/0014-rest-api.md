# Journal Entry 0014: REST API Layer

## Date

2026-07-15

## Goal

Expose the existing video processing pipeline through a FastAPI REST API.

## Scope

Phase 5.3: REST API

## Work Completed

### 1. Module Structure Created

`backend/src/api/`:

| File | Purpose |
|------|---------|
| `__init__.py` | Public API: exports `app` |
| `main.py` | FastAPI app assembly |
| `routes.py` | Endpoint definitions |
| `schemas.py` | Pydantic request/response models |
| `errors.py` | Exception → HTTP status mapping |

### 2. Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/health` | Health check |
| `GET` | `/version` | Application version |
| `POST` | `/process` | Process video |

### 3. Request Schema (POST /process)

```json
{
    "input_path": "/path/to/input.mp4",
    "output_path": "/path/to/output.mp4",
    "removal_percentage": 10.0,
    "strategy": "distributed",
    "seed": null,
    "block_size": 30,
    "min_gap": 1
}
```

### 4. Response Schema (POST /process)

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

### 5. Error Mapping

| Service Error | HTTP Status | Error Code |
|---------------|-------------|------------|
| `InvalidRequestError` | 400 | `invalid_request` |
| `AnalyzerServiceError` | 422 | `analyzer_error` |
| `PlannerServiceError` | 422 | `planner_error` |
| `ExecutorServiceError` | 500 | `executor_error` |
| `ServiceError` (base) | 500 | `service_error` |
| `Exception` (unexpected) | 500 | `internal_error` |
| Pydantic validation | 422 | (default FastAPI) |

### 6. Tests Created

| Test Class | Tests | Coverage |
|------------|-------|----------|
| `TestHealthEndpoint` | 2 | Status code, content type |
| `TestVersionEndpoint` | 2 | Version string, format |
| `TestProcessEndpoint` | 9 | Success, param forwarding, defaults, missing fields, boundary values |
| `TestServiceErrorMapping` | 5 | 400, 422 (analyzer/planner), 500 (executor/unexpected) |
| `TestErrorFormat` | 2 | Detail field, validation format |
| **Total** | **22** | All pass |

### 7. Key Design Decisions

1. **API is thin layer**: No business logic in API. All requests forwarded to `video_service`.
2. **Pydantic schemas**: Request validation at API boundary via Pydantic models.
3. **Error handlers**: Service errors mapped to HTTP status codes. No error logic duplicated.
4. **Single router**: All routes in one router, registered on app in `main.py`.
5. **Version constant**: Single source of truth in `routes.py`.

## Files Created/Modified

### Created

- `backend/src/api/__init__.py` — Public API
- `backend/src/api/main.py` — FastAPI app
- `backend/src/api/routes.py` — Endpoints
- `backend/src/api/schemas.py` — Pydantic schemas
- `backend/src/api/errors.py` — Error handlers
- `backend/tests/unit/test_api.py` — 22 unit tests
- `docs/implementation/notes/task-9-rest-api.md` — Implementation notes
- `docs/journal/0014-rest-api.md` — This journal entry

### Modified

- `backend/src/main.py` — Now imports app from `src.api`
- `backend/tests/unit/test_main.py` — Updated for new API structure
- `docs/CHANGELOG.md` — Added REST API entries

## Test Results

```
428 passed, 1 warning in 2.46s
```

(244 Frame Planner + 87 Video Analyzer + 35 Video Executor + 38 Video Service + 22 REST API + 2 main)

## Self Review Checklist

- [x] API only forwards requests
- [x] Service owns orchestration
- [x] Planner unchanged
- [x] Analyzer unchanged
- [x] Executor unchanged
- [x] No duplicated business logic
- [x] No authentication introduced
- [x] No database introduced
- [x] No websocket introduced
- [x] Tests pass (22/22 API, 428/428 total)

## Related Documents

- [Implementation Notes](../implementation/notes/task-9-rest-api.md)
- [Architecture Overview](../ARCHITECTURE.md)

## Notes for Future Agents

1. REST API is in `backend/src/api/`
2. Import pattern: `from src.api import app`
3. All 428 tests pass
4. API is synchronous (no async workers)
5. Error handlers registered in `errors.py`
6. Pydantic handles request validation; service handles business validation

# Release Notes — Video Trimmer v1.0.0

**Release Date**: 2026-07-15
**Status**: Release Candidate

---

## Features

### Frame Planner
- Deterministic frame removal planning with three strategies: distributed, random, uniform
- Adaptive block generation with proportional quota assignment
- Min-gap enforcement across block boundaries
- Seed-based PRNG for reproducible results
- Comprehensive validation and feasibility checking

### Video Analyzer
- FFprobe-based video metadata extraction
- Frame rate parsing (including NTSC fractional rates)
- Duration extraction with fallback chain
- Support for multiple container formats

### FFmpeg Executor
- Select filter-based frame removal
- PTS timestamp recalculation after frame removal
- Audio stream preservation (copy codec)
- Process timeout and error handling

### Video Service
- Orchestration layer coordinating analyzer → planner → executor
- Progress reporting via callback pattern
- Service-level error wrapping

### REST API
- FastAPI endpoints: `/health`, `/version`, `/process`
- Pydantic request/response validation
- Service error → HTTP status mapping

### User Interface
- React-based desktop UI with Tailwind CSS
- Form with slider, dropdown, and advanced settings
- Progress indicator and result panel
- Error display from API responses

---

## Architecture Summary

```
User Interface (React)
    ↓
REST API (FastAPI)
    ↓
Video Service (orchestration)
    ↓
┌───────────┬───────────────┬────────────────┐
│ Video     │ Frame         │ FFmpeg         │
│ Analyzer  │ Planner       │ Executor       │
│ (ffprobe) │ (pure logic)  │ (subprocess)   │
└───────────┴───────────────┴────────────────┘
```

- **Frontend**: React 18 + TypeScript + Tailwind CSS (Tauri desktop)
- **Backend**: Python 3.11 + FastAPI + Pydantic
- **Video Engine**: FFmpeg/FFprobe (external dependency)
- **Testing**: pytest (backend), Vitest (frontend)

---

## Testing Summary

| Module | Tests | Status |
|--------|-------|--------|
| Frame Planner | 244 | ✅ All pass |
| Video Analyzer | 87 | ✅ All pass |
| FFmpeg Executor | 35 | ✅ All pass |
| Video Service | 38 | ✅ All pass |
| REST API | 22 | ✅ All pass |
| UI Components | 21 | ✅ All pass |
| **Total** | **449** | **✅ All pass** |

### Quality Gates

| Gate | Status |
|------|--------|
| All tests pass | ✅ |
| Lint passes (ruff) | ✅ |
| Formatting passes (ruff) | ✅ |
| No TODO/FIXME | ✅ |
| Documentation complete | ✅ |
| Version numbers consistent | ✅ |

---

## Known Limitations

1. **No authentication**: API is open. Add auth for production.
2. **No file upload**: Paths must be local to the server.
3. **Synchronous processing**: Long videos block the request.
4. **No progress streaming**: Progress is simulated client-side.
5. **Single video processing**: No batch/bulk processing.
6. **No preview**: Cannot preview before processing.
7. **FFmpeg dependency**: Requires FFmpeg installed on system.
8. **No error recovery**: Failed processing must be restarted.

---

## Installation

### Prerequisites
- Python 3.11.x
- Node.js 18+
- FFmpeg (on PATH)

### Backend
```bash
cd backend
pip install -e .
```

### Frontend
```bash
cd frontend
npm install
```

---

## Usage

### Start Backend
```bash
cd backend
uvicorn src.main:app --reload
```

### Start Frontend
```bash
cd frontend
npm run dev
```

### API Example
```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{
    "input_path": "/path/to/input.mp4",
    "output_path": "/path/to/output.mp4",
    "removal_percentage": 10.0,
    "strategy": "distributed"
  }'
```

---

## Module Status

| Module | Location | Status |
|--------|----------|--------|
| Frame Planner | `backend/src/frame_planner/` | ✅ Complete |
| Video Analyzer | `backend/src/video_analyzer/` | ✅ Complete |
| FFmpeg Executor | `backend/src/video_executor/` | ✅ Complete |
| Video Service | `backend/src/video_service/` | ✅ Complete |
| REST API | `backend/src/api/` | ✅ Complete |
| UI | `frontend/src/` | ✅ Complete |

---

## Documentation

- **README**: `README.md`
- **Architecture**: `docs/ARCHITECTURE.md`
- **Changelog**: `docs/CHANGELOG.md`
- **Journal**: `docs/journal/` (15 entries)
- **Implementation Notes**: `docs/implementation/notes/` (8 files)
- **Specifications**: `docs/specifications/`
- **ADR**: `docs/decisions/`

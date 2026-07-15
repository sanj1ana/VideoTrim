# Journal Entry 0015: User Interface

## Date

2026-07-15

## Goal

Implement a minimal desktop/web UI that consumes ONLY the REST API.

## Scope

Phase 6: User Interface

## Work Completed

### 1. Module Structure Created

`frontend/src/`:

| File | Purpose |
|------|---------|
| `services/api.ts` | API client for backend communication |
| `types/api.ts` | TypeScript types for API |
| `components/ProcessForm.tsx` | Main processing form |
| `components/ResultPanel.tsx` | Processing result display |
| `components/ErrorDisplay.tsx` | Error message display |
| `components/ProgressIndicator.tsx` | Processing progress indicator |
| `components/__tests__/ProcessForm.test.tsx` | 8 tests |
| `components/__tests__/ResultPanel.test.tsx` | 6 tests |
| `components/__tests__/ErrorDisplay.test.tsx` | 3 tests |
| `components/__tests__/ProgressIndicator.test.tsx` | 4 tests |
| `test/setup.ts` | Test setup file |

### 2. UI Architecture

```
User Interface (React)
    │
    ├─ ProcessForm (input/output paths, settings)
    │
    ├─ ProgressIndicator (processing status)
    │
    ├─ ErrorDisplay (API errors)
    │
    └─ ResultPanel (processing results)
         │
         ▼
    API Service (services/api.ts)
         │
         ▼
    REST API (FastAPI backend)
         │
         ▼
    Video Service → Analyzer → Planner → Executor
```

### 3. Screen Layout

```
┌─────────────────────────────────────┐
│         Video Trimmer               │
├─────────────────────────────────────┤
│  Input Video  [________________]    │
│  Output Video [________________]    │
│                                     │
│  Removal Percentage: [====] 10%     │
│  Strategy: [distributed      ▼]    │
│                                     │
│  ▶ Advanced Settings                │
│    Seed: [________]                 │
│    Block Size: [30]                 │
│    Min Gap: [1]                     │
│                                     │
│  [      Process Video      ]        │
│                                     │
│  ┌─ Progress ─────────────────┐    │
│  │ ⏳ Analyzing video...      │    │
│  └────────────────────────────┘    │
│                                     │
│  ┌─ Result ──────────────────┐     │
│  │ ✓ Processing Complete     │     │
│  │ Frames Removed: 90        │     │
│  │ Actual Percentage: 10%    │     │
│  │ Strategy: distributed     │     │
│  │ Seed: 42                  │     │
│  └───────────────────────────┘     │
└─────────────────────────────────────┘
```

### 4. API Interaction Flow

1. User fills form (input path, output path, settings)
2. User clicks "Process Video"
3. UI calls `POST /process` via API service
4. UI shows progress indicator
5. On success: UI shows ResultPanel
6. On error: UI shows ErrorDisplay

### 5. Tests Created

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `ProcessForm.test.tsx` | 8 | Rendering, validation, submission, disabled states |
| `ResultPanel.test.tsx` | 6 | Result fields display |
| `ErrorDisplay.test.tsx` | 3 | Error message, status code, dismiss |
| `ProgressIndicator.test.tsx` | 4 | Status labels |
| **Total** | **21** | All pass |

### 6. Key Design Decisions

1. **API-only communication**: UI calls REST API only. No direct module access.
2. **No business logic**: UI contains zero business logic. All validation happens on backend.
3. **Progress simulation**: Since API is synchronous, progress stages are simulated via timers.
4. **Error display**: API errors shown as-is. No internal exception inspection.
5. **Form validation**: Minimal client-side validation (required fields). Backend validates everything.

## Files Created/Modified

### Created

- `frontend/src/services/api.ts` — API client
- `frontend/src/types/api.ts` — TypeScript types
- `frontend/src/components/ProcessForm.tsx` — Main form
- `frontend/src/components/ResultPanel.tsx` — Result display
- `frontend/src/components/ErrorDisplay.tsx` — Error display
- `frontend/src/components/ProgressIndicator.tsx` — Progress indicator
- `frontend/src/components/__tests__/ProcessForm.test.tsx` — Form tests
- `frontend/src/components/__tests__/ResultPanel.test.tsx` — Result tests
- `frontend/src/components/__tests__/ErrorDisplay.test.tsx` — Error tests
- `frontend/src/components/__tests__/ProgressIndicator.test.tsx` — Progress tests
- `frontend/src/test/setup.ts` — Test setup
- `docs/implementation/notes/task-10-ui.md` — Implementation notes
- `docs/journal/0015-user-interface.md` — This journal entry

### Modified

- `frontend/src/App.tsx` — Now uses UI components
- `frontend/vite.config.ts` — Added Vitest configuration
- `docs/CHANGELOG.md` — Added UI entries

## Test Results

```
Backend:  428 passed, 1 warning in 2.45s
Frontend: 21 passed (4 test files) in 2.48s
```

## Self Review Checklist

- [x] UI contains zero business logic
- [x] UI communicates only with REST API
- [x] Backend unchanged
- [x] Planner unchanged
- [x] Analyzer unchanged
- [x] Executor unchanged
- [x] Service unchanged
- [x] Tests pass (21/21 frontend, 428/428 backend)

## Related Documents

- [Implementation Notes](../implementation/notes/task-10-ui.md)
- [Architecture Overview](../ARCHITECTURE.md)

## Notes for Future Agents

1. UI is in `frontend/src/`
2. API service is in `frontend/src/services/api.ts`
3. Components are in `frontend/src/components/`
4. Tests use Vitest + @testing-library/react
5. All 21 frontend tests pass
6. UI calls REST API at `http://localhost:8000`

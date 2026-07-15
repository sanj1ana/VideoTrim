# Task 10: User Interface — Implementation Notes

## Overview

The UI is a React application that consumes ONLY the REST API.
Contains ZERO business logic — only user interaction and API calls.

## Architecture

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
```

## Components

| Component | Responsibility |
|-----------|---------------|
| `ProcessForm` | User input form with all processing parameters |
| `ResultPanel` | Displays processing results |
| `ErrorDisplay` | Shows API errors in user-friendly format |
| `ProgressIndicator` | Shows processing progress |

## API Service

`services/api.ts`:
- `processVideo(request)` — calls `POST /process`
- `getHealth()` — calls `GET /health`
- `getVersion()` — calls `GET /version`
- `ApiRequestError` — custom error class for API errors

## Screen Layout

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

## API Interaction Flow

1. User fills form (input path, output path, settings)
2. User clicks "Process Video"
3. UI calls `POST /process` via API service
4. UI shows progress indicator
5. On success: UI shows ResultPanel
6. On error: UI shows ErrorDisplay

## Design Decisions

1. **API-only communication**: UI calls REST API only. No direct module access.
2. **No business logic**: UI contains zero business logic. All validation happens on backend.
3. **Progress simulation**: Since API is synchronous, progress stages are simulated via timers.
4. **Error display**: API errors shown as-is. No internal exception inspection.
5. **Form validation**: Minimal client-side validation (required fields). Backend validates everything.

## Test Coverage

- ProcessForm: 8 tests
- ResultPanel: 6 tests
- ErrorDisplay: 3 tests
- ProgressIndicator: 4 tests
- **Total: 21 tests**

## Tech Stack

- React 18
- TypeScript
- Tailwind CSS
- Vitest + @testing-library/react

## Specification References

- ARCHITECTURE.md: Frontend Layer (presentation only)
- ADR-001: Frontend technology (Tauri + React)

# Project Structure

## Overview

This document describes the directory structure of the Video Trimmer project, explaining the purpose and responsibility of each directory and file.

## Root Directory

```
VideoTrimmer/
├── frontend/              # Tauri + React frontend application
├── backend/               # Python backend application
├── docs/                  # Project documentation
├── .gitignore             # Git ignore rules
├── .pre-commit-config.yaml # Pre-commit hooks configuration
├── Makefile               # Development commands
└── README.md              # Project overview
```

## Frontend Structure

```
frontend/
├── src-tauri/             # Tauri (Rust) source code
│   ├── src/
│   │   ├── main.rs        # Application entry point
│   │   └── lib.rs         # Library code and commands
│   ├── icons/             # Application icons
│   ├── Cargo.toml         # Rust dependencies
│   ├── build.rs           # Build script
│   └── tauri.conf.json    # Tauri configuration
├── src/
│   ├── components/        # React components
│   ├── hooks/             # Custom React hooks
│   ├── services/          # API service layer
│   ├── types/             # TypeScript type definitions
│   ├── utils/             # Utility functions
│   ├── assets/            # Static assets
│   ├── App.tsx            # Main application component
│   ├── main.tsx           # Entry point
│   └── index.css          # Global styles
├── public/                # Public static files
├── package.json           # npm dependencies
├── tsconfig.json          # TypeScript configuration
├── vite.config.ts         # Vite configuration
├── tailwind.config.js     # Tailwind CSS configuration
└── postcss.config.js      # PostCSS configuration
```

### Frontend Directory Responsibilities

- **src-tauri/**: Contains Rust code for the Tauri desktop application shell
- **src/components/**: Reusable React UI components
- **src/hooks/**: Custom React hooks for shared logic
- **src/services/**: API communication layer (presentation only)
- **src/types/**: TypeScript type definitions and interfaces
- **src/utils/**: Helper functions and utilities
- **src/assets/**: Images, fonts, and other static assets
- **public/**: Files served directly (favicon, etc.)

## Backend Structure

```
backend/
├── src/
│   ├── api/               # API endpoints and routes
│   ├── core/              # Core business logic
│   ├── models/            # Data models (Pydantic)
│   ├── services/          # Business logic services
│   ├── utils/             # Utility functions
│   └── main.py            # Application entry point
├── tests/
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   ├── __init__.py
│   ├── conftest.py        # Test configuration
│   └── test_*.py          # Test files
├── pyproject.toml         # Python project configuration
├── requirements.txt       # Production dependencies
└── requirements-dev.txt   # Development dependencies
```

### Backend Directory Responsibilities

- **src/api/**: HTTP endpoints, request/response handling
- **src/core/**: Core business logic and configuration
- **src/models/**: Pydantic data models for validation
- **src/services/**: Business logic orchestration
- **src/utils/**: Helper functions and utilities
- **tests/unit/**: Isolated component tests
- **tests/integration/**: Component interaction tests

## Documentation Structure

```
docs/
├── architecture/          # Architecture documentation
├── decisions/             # Architecture Decision Records (ADRs)
├── journal/               # Session journal entries
├── specifications/        # Feature specifications
├── guides/                # Development guides
├── ARCHITECTURE.md        # System architecture overview
├── CONTRIBUTING.md        # Contribution guidelines
├── CHANGELOG.md           # Project changelog
├── DEVELOPMENT_SETUP.md   # Development environment setup
├── PROJECT_OVERVIEW.md    # Project overview
├── PROJECT_STRUCTURE.md   # This file
├── ROADMAP.md             # Project roadmap
└── TECH_STACK.md          # Technology stack details
```

### Documentation Directory Responsibilities

- **architecture/**: System architecture diagrams and descriptions
- **decisions/**: Architecture Decision Records (ADRs)
- **journal/**: Session logs for continuity between agents
- **specifications/**: Feature specifications and requirements
- **guides/**: Step-by-step development guides

## File Responsibilities

### Configuration Files

| File | Purpose |
|------|---------|
| `.gitignore` | Specifies files Git should ignore |
| `.pre-commit-config.yaml` | Git hooks for code quality |
| `Makefile` | Development command shortcuts |
| `pyproject.toml` | Python project metadata and tool config |
| `package.json` | Frontend dependencies and scripts |
| `tsconfig.json` | TypeScript compiler options |
| `vite.config.ts` | Vite build tool configuration |
| `tailwind.config.js` | Tailwind CSS customization |
| `tauri.conf.json` | Tauri application settings |

### Source Files

| File | Purpose |
|------|---------|
| `frontend/src/main.tsx` | Frontend entry point |
| `frontend/src/App.tsx` | Root React component |
| `backend/src/main.py` | Backend entry point and API definition |

## Naming Conventions

### Files and Directories

- **Directories**: lowercase with hyphens (e.g., `video-processor`)
- **Python files**: lowercase with underscores (e.g., `video_processor.py`)
- **TypeScript files**: PascalCase for components (e.g., `VideoPlayer.tsx`), camelCase for utilities (e.g., `formatTime.ts`)
- **Configuration files**: lowercase with dots or hyphens (e.g., `tsconfig.json`)

### Code

- **Python**: snake_case for variables/functions, PascalCase for classes
- **TypeScript**: camelCase for variables/functions, PascalCase for components/interfaces
- **Constants**: UPPER_SNAKE_CASE in both languages

## Import Structure

### Frontend

```typescript
// Absolute imports with @ alias
import { VideoPlayer } from '@/components/VideoPlayer';
import { formatTime } from '@/utils/formatTime';
import type { VideoFile } from '@/types';
```

### Backend

```python
# Relative imports within package
from .models import VideoFile
from .services import VideoProcessor

# Absolute imports for external packages
from fastapi import APIRouter
from pydantic import BaseModel
```

## Adding New Components

### Frontend Component

1. Create file in `frontend/src/components/`
2. Export component as default
3. Add types to `frontend/src/types/` if needed
4. Import in parent component

### Backend Service

1. Create file in `backend/src/services/`
2. Define service class
3. Add models to `backend/src/models/` if needed
4. Register in API router if needed

## Related Documents

- [Architecture Overview](ARCHITECTURE.md)
- [Technology Stack](TECH_STACK.md)
- [Development Setup](DEVELOPMENT_SETUP.md)

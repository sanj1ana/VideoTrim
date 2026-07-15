# Technology Stack

## Overview

This document details the technology stack for the Video Trimmer application, including versions, purposes, and configuration details.

## Frontend Stack

### Tauri v2
- **Version**: 2.x
- **Purpose**: Desktop application framework
- **Why**: Lightweight, secure, native performance, Rust-based
- **Configuration**: `frontend/src-tauri/tauri.conf.json`

### React
- **Version**: 18.3.x
- **Purpose**: UI component library
- **Why**: Component-based architecture, large ecosystem, TypeScript support
- **Configuration**: `frontend/package.json`

### TypeScript
- **Version**: 5.6.x
- **Purpose**: Type-safe JavaScript
- **Why**: Better developer experience, catch errors at compile time
- **Configuration**: `frontend/tsconfig.json`

### Vite
- **Version**: 6.x
- **Purpose**: Build tool and development server
- **Why**: Fast HMR, optimized builds, modern tooling
- **Configuration**: `frontend/vite.config.ts`

### Tailwind CSS
- **Version**: 3.4.x
- **Purpose**: Utility-first CSS framework
- **Why**: Rapid UI development, consistent design system
- **Configuration**: `frontend/tailwind.config.js`

## Backend Stack

### Python
- **Version**: 3.11.x
- **Purpose**: Backend runtime
- **Why**: Strong ecosystem for video processing, AI/ML libraries
- **Configuration**: `backend/pyproject.toml`

### FastAPI
- **Version**: 0.109.x
- **Purpose**: API framework
- **Why**: High performance, automatic docs, type hints support
- **Configuration**: `backend/pyproject.toml`

### Pydantic
- **Version**: 2.6.x
- **Purpose**: Data validation
- **Why**: Type-safe data models, JSON schema generation
- **Configuration**: `backend/pyproject.toml`

## Video Engine

### FFmpeg
- **Purpose**: Video processing library
- **Why**: Industry standard, comprehensive format support, high performance
- **Usage**: Backend video encoding/decoding operations

## Development Tools

### Testing
- **pytest**: Python testing framework
- **pytest-cov**: Coverage reporting
- **pytest-asyncio**: Async test support

### Code Quality
- **ruff**: Python linter and formatter
- **mypy**: Static type checker
- **ESLint**: TypeScript/JavaScript linter

### Version Control
- **Git**: Source control
- **pre-commit**: Git hooks framework

### Build Tools
- **npm**: Frontend package management
- **pip**: Python package management
- **Make**: Task automation

## Version Matrix

| Component | Version | Status |
|-----------|---------|--------|
| Node.js | 18+ | Required |
| Python | 3.11.x | Required |
| Rust | Latest stable | Required for Tauri |
| Tauri CLI | 2.x | Required |
| FFmpeg | Latest stable | Required |

## Dependencies

### Frontend Dependencies
See `frontend/package.json` for complete list.

### Backend Dependencies
See `backend/requirements.txt` and `backend/requirements-dev.txt` for complete list.

## Configuration Files

| File | Purpose |
|------|---------|
| `frontend/tsconfig.json` | TypeScript configuration |
| `frontend/vite.config.ts` | Vite build configuration |
| `frontend/tailwind.config.js` | Tailwind CSS configuration |
| `backend/pyproject.toml` | Python project configuration |
| `.pre-commit-config.yaml` | Git hooks configuration |
| `Makefile` | Development commands |

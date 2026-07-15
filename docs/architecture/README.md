# Architecture Documentation

## Overview

This directory contains detailed architecture documentation for the Video Trimmer application.

## Purpose

Architecture documentation provides:
- System architecture diagrams
- Component interaction descriptions
- Data flow documentation
- Design patterns and principles

## Current Documentation

- [System Architecture](../ARCHITECTURE.md) - Main architecture overview
- [Architecture Principles](PRINCIPLES.md) - Engineering principles

## Architecture Diagrams

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Tauri)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   React UI  │  │   Hooks     │  │   Services Layer    │  │
│  │  (Presentation) │  │   (State)   │  │   (API Communication) │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP API
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Backend (Python)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   API Layer │  │  Services   │  │   Core Business     │  │
│  │  (FastAPI)  │──│  (Orchestration) │──│   Logic            │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│                              │                               │
│                              ▼                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Video Processing Pipeline                │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │  │
│  │  │ Analyzer │  │ Planner  │  │  Encoder (FFmpeg) │    │  │
│  │  └──────────┘  └──────────┘  └──────────────────┘    │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction

```
User → Frontend → API → Services → Core → Pipeline → FFmpeg
                                         ↓
                                      Output
```

## Design Patterns

### Layered Architecture

The application uses a layered architecture:
1. **Presentation Layer**: React UI components
2. **Application Layer**: API endpoints and services
3. **Domain Layer**: Core business logic
4. **Infrastructure Layer**: FFmpeg integration

### Dependency Injection

Services are injected into API endpoints:
- Loose coupling between components
- Easy to test with mocks
- Flexible configuration

### Repository Pattern

Data access is abstracted through repositories:
- Isolates data access logic
- Easy to switch data sources
- Centralized data operations

## Related Documents

- [Architecture Overview](../ARCHITECTURE.md)
- [Technology Stack](../TECH_STACK.md)
- [Project Structure](../PROJECT_STRUCTURE.md)
- [ADR-001: Frontend](../decisions/ADR-001-frontend.md)
- [ADR-002: Backend](../decisions/ADR-002-backend.md)
- [ADR-003: Video Engine](../decisions/ADR-003-video-engine.md)

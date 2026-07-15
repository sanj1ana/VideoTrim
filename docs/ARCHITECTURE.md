# System Architecture

## Overview

Video Trimmer follows a layered architecture with clear separation between presentation (frontend) and business logic (backend). The system is designed for maintainability, testability, and extensibility.

## High-Level Architecture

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

## Layer Responsibilities

### Frontend Layer

**Purpose**: Presentation and user interaction only.

**Components**:
- **React UI**: Renders interface, handles user input
- **Hooks**: Manages local state and side effects
- **Services**: Communicates with backend API

**Rules**:
- NO business logic
- NO video processing
- NO data transformation (beyond display formatting)
- Only sends/receives data via API

### Backend Layer

**Purpose**: All business logic and data processing.

**Components**:
- **API Layer**: HTTP endpoints, request validation, response formatting
- **Services**: Orchestrate business operations
- **Core**: Domain logic, configuration, shared utilities
- **Models**: Data structures and validation

**Rules**:
- ALL business logic resides here
- ALL video processing occurs here
- ALL data validation occurs here
- Exposes REST API for frontend

### Video Processing Pipeline

**Purpose**: Handle video analysis, planning, and encoding.

**Components**:
- **Video Analyzer**: Examines input video structure
- **Frame Planner**: Determines frame modifications
- **Video Encoder**: Generates output video using FFmpeg

**Rules**:
- Isolated from API layer
- Loosely coupled components
- Each component has single responsibility

## Data Flow

### Request Flow

```
User Action → React UI → Services Layer → HTTP Request → API Layer → Services → Core Logic
```

### Response Flow

```
Core Logic → Services → API Layer → HTTP Response → Services Layer → React UI → User Display
```

### Video Processing Flow

```
Input Video → Analyzer → Planner → Encoder → Output Video
```

## Component Communication

### Frontend to Backend

- **Protocol**: HTTP/REST
- **Format**: JSON
- **Authentication**: TBD (future)
- **Error Handling**: Standard HTTP status codes

### Backend Internal

- **Pattern**: Dependency injection
- **Communication**: Direct method calls
- **Error Handling**: Exceptions with proper logging

## Design Principles

### Separation of Concerns

Each layer has a single, well-defined responsibility:
- Frontend: Presentation
- Backend: Business Logic
- Pipeline: Video Processing

### Loose Coupling

Components are independent and interchangeable:
- Services don't know about API transport
- Pipeline components don't know about each other's implementation
- Frontend doesn't know about backend implementation

### High Cohesion

Related functionality is grouped together:
- All video processing in pipeline
- All API handling in API layer
- All UI components in components directory

## Security Considerations

### Frontend

- No sensitive data storage
- No business logic execution
- Input sanitization for display only

### Backend

- Input validation at API boundary
- Secure file handling
- No arbitrary code execution
- Resource limits for processing

## Scalability Considerations

### Horizontal Scaling

- Stateless API design
- No server-side sessions
- Processing can be distributed

### Vertical Scaling

- Efficient video processing
- Memory management for large files
- Progress reporting for long operations

## Error Handling

### Frontend

- Display user-friendly error messages
- Log errors for debugging
- Graceful degradation

### Backend

- Structured error responses
- Comprehensive logging
- Error categorization (validation, processing, system)

## Testing Strategy

### Frontend

- Unit tests for utilities
- Component tests for UI
- Integration tests for API communication

### Backend

- Unit tests for business logic
- Integration tests for API endpoints
- End-to-end tests for video processing

## Future Considerations

### Potential Extensions

- Plugin system for custom processors
- Batch processing support
- Cloud processing option
- Real-time preview

### Architecture Evolution

- Microservices for scaling
- Event-driven processing
- Caching layer for performance
- Message queue for async processing

## Related Documents

- [Technology Stack](TECH_STACK.md)
- [Project Structure](PROJECT_STRUCTURE.md)
- [Architecture Decisions](decisions/)

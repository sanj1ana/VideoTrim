# Project Glossary

## Overview

This document defines all important terminology used in the Video Trimmer project. All documentation, code comments, and commit messages must consistently use these definitions.

## Video Processing Terms

### Video Analyzer

**Definition**: The component responsible for examining input video structure and extracting metadata.

**Responsibilities**:
- Extract video metadata (duration, resolution, codec, frame rate)
- Analyze frame structure
- Detect video format and encoding
- Report video properties

**Location**: Backend pipeline component

**Related**: [Frame Planner](#frame-planner), [Video Encoder](#video-encoder)

### Frame Planner

**Definition**: The component responsible for determining how video frames should be modified.

**Responsibilities**:
- Analyze frame relationships
- Plan frame modifications
- Generate modification instructions
- Optimize frame processing order

**Location**: Backend pipeline component

**Related**: [Video Analyzer](#video-analyzer), [Video Encoder](#video-encoder)

### Video Encoder

**Definition**: The component responsible for generating output video using FFmpeg.

**Responsibilities**:
- Execute frame modifications
- Encode output video
- Handle format conversion
- Manage FFmpeg processes

**Location**: Backend pipeline component

**Related**: [Video Analyzer](#video-analyzer), [Frame Planner](#frame-planner)

### Mutation

**Definition**: A modification applied to a video frame or sequence of frames.

**Types**:
- **Frame Mutation**: Modification to individual frames
- **Sequence Mutation**: Modification to frame sequences
- **Metadata Mutation**: Modification to video metadata

**Example**: Changing frame order, adjusting timing, modifying visual properties

### Block

**Definition**: A contiguous group of frames treated as a unit for processing.

**Usage**:
- Frame analysis operates on blocks
- Mutations can target specific blocks
- Processing efficiency improves with block-based operations

**Example**: A 30-frame block at 30fps represents 1 second of video

### Seed

**Definition**: A value used to initialize pseudo-random number generators for reproducible results.

**Usage**:
- Ensures consistent output across runs
- Enables reproducible mutations
- Allows recreation of specific modifications

**Example**: `seed=42` produces the same frame modifications every time

### Preset

**Definition**: A predefined configuration for video processing operations.

**Types**:
- **Quality Preset**: Defines output quality settings
- **Speed Preset**: Defines processing speed trade-offs
- **Format Preset**: Defines output format settings

**Example**: "Fast Draft", "High Quality", "Web Optimized"

### Output

**Definition**: The result of video processing operations.

**Types**:
- **Video Output**: The processed video file
- **Metadata Output**: Processing statistics and information
- **Log Output**: Processing logs and debug information

**Location**: `output/` directory (configurable)

## Architecture Terms

### ADR (Architecture Decision Record)

**Definition**: A document that captures an important architectural decision with its context and consequences.

**Format**: See [ADR Template](AI_AGENT_GUIDE.md#adr-template)

**Location**: `docs/decisions/`

**Naming**: `ADR-NNN-title.md`

### Journal

**Definition**: A chronological record of work sessions, decisions, and progress.

**Purpose**:
- Provides session continuity
- Documents work progress
- Records decisions and findings
- Enables handoff between agents

**Location**: `docs/journal/`

**Naming**: `NNNN-description.md`

### Specification

**Definition**: A detailed document describing requirements, user stories, and acceptance criteria for a feature.

**Purpose**:
- Defines what needs to be built
- Provides acceptance criteria
- Enables review before implementation
- Creates accountability

**Location**: `docs/specifications/`

**Naming**: `NNNN-feature-name.md`

### Module

**Definition**: A self-contained unit of code with a specific responsibility.

**Types**:
- **Frontend Module**: React component or hook
- **Backend Module**: Python package or service
- **Pipeline Module**: Video processing component

**Characteristics**:
- Single responsibility
- Well-defined interface
- Minimal dependencies
- Testable in isolation

## Development Terms

### Phase

**Definition**: A major stage of project development with specific goals and milestones.

**Current Phases**:
1. Project Foundation (Complete)
2. Core Infrastructure (Current)
3. Video Analysis
4. Frame Planning
5. Video Encoding
6. User Interface
7. Integration & Testing
8. Release & Distribution

**Location**: [ROADMAP.md](ROADMAP.md)

### Milestone

**Definition**: A specific deliverable or achievement within a phase.

**Characteristics**:
- Clearly defined
- Measurable
- Has acceptance criteria
- Can be verified complete

**Example**: "Video upload endpoint implemented and tested"

### Convention

**Definition**: An agreed-upon standard or pattern used consistently throughout the project.

**Examples**:
- Naming conventions
- Code formatting rules
- Documentation standards
- Commit message format

## Technology Terms

### Tauri

**Definition**: A framework for building lightweight, secure desktop applications with web technologies and Rust.

**Usage**: Provides the desktop application shell for Video Trimmer

**Version**: v2.x

### React

**Definition**: A JavaScript library for building user interfaces with components.

**Usage**: Frontend UI framework

**Version**: 18.x

### FastAPI

**Definition**: A modern, fast Python web framework for building APIs with automatic documentation.

**Usage**: Backend API framework

**Version**: 0.109.x

### FFmpeg

**Definition**: A complete, cross-platform solution to record, convert and stream audio and video.

**Usage**: Video processing engine

**Integration**: External process spawning

### Pydantic

**Definition**: Data validation and settings management using Python type annotations.

**Usage**: Data models and validation

**Version**: 2.6.x

## Process Terms

### Pipeline

**Definition**: A sequence of processing stages where output of one stage is input to the next.

**Video Processing Pipeline**:
```
Input Video → Analyzer → Planner → Encoder → Output Video
```

### Service

**Definition**: A component that orchestrates business operations.

**Types**:
- **API Service**: Handles HTTP requests/responses
- **Business Service**: Orchestrates business logic
- **Infrastructure Service**: Handles external dependencies

### Hook

**Definition**: A function that lets you "hook into" React state and lifecycle features.

**Usage**: Frontend state management and side effects

**Example**: `useVideoPlayer`, `useProcessingStatus`

## Quality Terms

### Test Coverage

**Definition**: The percentage of code that is executed during testing.

**Target**: > 80% for backend, > 70% for frontend

### Code Review

**Definition**: The process of examining code changes before they are merged.

**Requirements**:
- All tests must pass
- Linting must pass
- Documentation must be updated
- At least one review required

### Technical Debt

**Definition**: The implied cost of additional rework caused by choosing an easy solution now instead of using a better approach that would take longer.

**Management**:
- Track in journal entries
- Prioritize in roadmap
- Address regularly
- Document when accepted

## File and Directory Terms

### Root Directory

**Definition**: The top-level directory of the project (`D:\VideoTrimmer`).

### Frontend Directory

**Definition**: Contains the Tauri + React application (`frontend/`).

### Backend Directory

**Definition**: Contains the Python + FastAPI application (`backend/`).

### Docs Directory

**Definition**: Contains all project documentation (`docs/`).

### Source Directory

**Definition**: Contains application source code.

- Frontend: `frontend/src/`
- Backend: `backend/src/`

## Abbreviations

| Abbreviation | Full Form |
|--------------|-----------|
| ADR | Architecture Decision Record |
| API | Application Programming Interface |
| CSS | Cascading Style Sheets |
| FFmpeg | Fast Forward MPEG |
| HMR | Hot Module Replacement |
| HTML | HyperText Markup Language |
| HTTP | HyperText Transfer Protocol |
| JSON | JavaScript Object Notation |
| REST | Representational State Transfer |
| SSIM | Structural Similarity Index |
| URL | Uniform Resource Locator |
| Vite | Next Generation Frontend Tooling |

## Usage Guidelines

### Consistency

- Always use terms as defined in this glossary
- If a term is not defined here, use industry-standard meaning
- When introducing new terms, add them to this glossary

### Documentation

- Link to glossary terms when first used in a document
- Use consistent terminology across all documents
- Update glossary when new terms are introduced

### Code

- Use glossary terms in variable names, function names, and comments
- Keep code terminology consistent with documentation
- Document any deviations from glossary terms

---

**Last Updated**: 2026-07-15

**Maintainer**: Project Contributors

**Review Frequency**: When new terms are introduced or existing terms change

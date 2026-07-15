# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Initial project foundation
- Project structure documentation
- Architecture Decision Records
- Frame Planner specification (Draft) (2026-07-15)
- Journal entry 0002 for specification work
- Frame Planner requirements document (Draft) (2026-07-15)
- Journal entry 0003 for requirements review
- Journal entry 0004 for design review and approval
- Frame Planner implementation plan (2026-07-15)
- Journal entry 0005 for implementation planning
- Implementation directory structure (2026-07-15)
- Frame Planner core data models: VideoMetadata, PlannerConfig, Block, FrameRemovalPlan, Strategy (2026-07-15)
- Frame Planner module package (`backend/src/frame_planner/`) (2026-07-15)
- 49 unit tests for Frame Planner models (2026-07-15)
- Journal entry 0006 for Task 1 implementation (2026-07-15)
- Frame Planner validation engine: ValidationError, PlanningError, validate_metadata, validate_config, validate_feasibility, calculate_max_removals (2026-07-15)
- 37 unit tests for Frame Planner validation (2026-07-15)
- Journal entry 0007 for Task 2 implementation (2026-07-15)
- Frame Planner adaptive block generator: create_adaptive_blocks, assign_quotas (2026-07-15)
- 51 unit tests for Frame Planner block generator (2026-07-15)
- Algorithm documentation for adaptive block generator (2026-07-15)
- Journal entry 0008 for Task 3 implementation (2026-07-15)
- Frame Planner distribution engine: initialize_rng, is_valid_position, distribute_in_block, distribute_strategy_distributed, distribute_strategy_random, distribute_strategy_uniform (2026-07-15)
- 55 unit tests for Frame Planner distribution engine (2026-07-15)
- Algorithm documentation for distribution engine (2026-07-15)
- Journal entry 0009 for Task 4 implementation (2026-07-15)
- Frame Planner orchestrator: plan_removal (2026-07-15)
- 50 integration tests for Frame Planner orchestrator (2026-07-15)
- Algorithm documentation for orchestrator (2026-07-15)
- Journal entry 0010 for Task 5 implementation (2026-07-15)
- Cross-block min-gap enforcement in distribution engine (2026-07-15)
- Video Analyzer module: analyze_video, ffprobe wrapper, metadata parser (2026-07-15)
- Video Analyzer domain exceptions: AnalyzerError, FileNotFoundError, UnsupportedMediaTypeError, CorruptedMediaError, FFprobeError, InvalidMetadataError (2026-07-15)
- 87 unit tests for Video Analyzer (2026-07-15)
- Implementation notes for Video Analyzer (2026-07-15)
- Journal entry 0011 for Video Analyzer implementation (2026-07-15)
- Video Executor module: execute_removal, FFmpeg command builder, filter graph generation (2026-07-15)
- Video Executor domain exceptions: ExecutorError, FFmpegError, FFmpegNotFoundError, ProcessFailureError, InvalidInputError, InvalidOutputPathError, InterruptedExecutionError (2026-07-15)
- 35 unit tests for Video Executor (2026-07-15)
- Implementation notes for Video Executor (2026-07-15)
- Journal entry 0012 for Video Executor implementation (2026-07-15)
- Video Service module: process_video orchestration (2026-07-15)
- Video Service models: ProcessingStatus, ProgressEvent, ProcessingResult (2026-07-15)
- Video Service domain exceptions: ServiceError, AnalyzerServiceError, PlannerServiceError, ExecutorServiceError, InvalidRequestError (2026-07-15)
- Progress reporting via callback pattern (2026-07-15)
- 38 unit tests for Video Service (2026-07-15)
- Implementation notes for Video Service (2026-07-15)
- Journal entry 0013 for Video Service implementation (2026-07-15)
- REST API layer: FastAPI endpoints for /health, /version, /process (2026-07-15)
- API schemas: ProcessRequest, ProcessResponse, HealthResponse, VersionResponse, ErrorResponse (2026-07-15)
- API error handlers mapping service errors to HTTP status codes (2026-07-15)
- 22 unit tests for REST API (2026-07-15)
- Implementation notes for REST API (2026-07-15)
- Journal entry 0014 for REST API implementation (2026-07-15)
- UI components: ProcessForm, ResultPanel, ErrorDisplay, ProgressIndicator (2026-07-15)
- API service layer for frontend (2026-07-15)
- TypeScript types for API communication (2026-07-15)
- 21 unit tests for UI components (2026-07-15)
- Implementation notes for UI (2026-07-15)
- Journal entry 0015 for UI implementation (2026-07-15)

### Changed

- Frame Planner specification status: Draft → Approved (2026-07-15)
- Frame Planner requirements status: Draft → Approved (2026-07-15)
- Removed implementation-specific language from specifications
- Fixed inconsistencies in examples
- Fixed negative quota bug in pseudocode
- Architecture audit and refinement (2026-07-15)
- Added AI Agent Guide for future development
- Added Architecture Principles documentation
- Added Project Glossary for consistent terminology
- Added MIT License file
- Added pytest configuration (conftest.py)
- Updated ROADMAP.md with specification gates
- Updated architecture documentation with principles reference

## [0.1.0] - 2026-07-15

### Added

#### Project Structure
- Created root directory structure
- Established frontend and backend separation
- Set up documentation directory

#### Frontend
- Initialized Tauri v2 project
- Configured React 18 with TypeScript
- Set up Vite build tool
- Integrated Tailwind CSS
- Created basic application skeleton
- Added ESLint configuration

#### Backend
- Initialized Python 3.11 project
- Set up FastAPI framework
- Configured Pydantic for data validation
- Created project structure with clear separation
- Added pytest for testing
- Configured ruff for linting

#### Development Tooling
- Set up Git repository
- Configured pre-commit hooks
- Added Makefile for common commands
- Set up conventional commits
- Configured linting and formatting tools

#### Documentation
- Created README.md
- Added PROJECT_OVERVIEW.md
- Documented TECH_STACK.md
- Created PROJECT_STRUCTURE.md
- Added ARCHITECTURE.md
- Created ROADMAP.md
- Added CONTRIBUTING.md
- Created CHANGELOG.md (this file)
- Added DEVELOPMENT_SETUP.md
- Established Architecture Decision Records (ADR) system
- Created session journal system

### Architecture Decisions
- ADR-001: Frontend technology selection (Tauri + React)
- ADR-002: Backend technology selection (Python + FastAPI)
- ADR-003: Video engine selection (FFmpeg)

### Technical Details

#### Frontend Dependencies
- @tauri-apps/api: ^2.0.0
- react: ^18.3.1
- react-dom: ^18.3.1
- typescript: ^5.6.0
- vite: ^6.0.0
- tailwindcss: ^3.4.13

#### Backend Dependencies
- fastapi: >=0.109.0
- uvicorn: >=0.27.0
- pydantic: >=2.6.0
- pytest: >=8.0.0
- ruff: >=0.3.0

### Notes
- This is the initial release establishing project foundation
- No application logic implemented yet
- Focus on structure, tooling, and documentation
- Ready for feature development to begin

## Version History

- **0.1.0** - Initial project foundation (2026-07-15)

## Future Releases

See [ROADMAP.md](ROADMAP.md) for planned features and milestones.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on contributing to this project.

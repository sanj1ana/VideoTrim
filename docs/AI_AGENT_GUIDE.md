# AI Agent Guide

## Overview

This document is the **mandatory reference** for every AI engineering agent working on the Video Trimmer project. It defines the complete engineering workflow, standards, and rules. Future prompts should simply reference this document.

## Repository Philosophy

### Core Principles

1. **Self-Documenting Repository**: The repository must be the single source of truth. No previous conversations should be required.
2. **Specification Before Implementation**: Every feature must be specified before implementation begins.
3. **Documentation First**: Documentation is a first-class deliverable, not an afterthought.
4. **Separation of Concerns**: Business logic exists ONLY in the backend. Frontend is presentation-only.
5. **Quality Over Speed**: Maintainability, testability, and clarity are prioritized.

### Architecture Rules

- **Frontend**: Presentation and user interaction only. NO business logic.
- **Backend**: ALL business logic, video processing, and data validation.
- **Pipeline**: Video analysis, planning, and encoding (loosely coupled).
- **Communication**: REST API with JSON payloads.

## Required Reading Order

Before starting any work, read documents in this order:

1. **README.md** - Project overview and quick start
2. **AI_AGENT_GUIDE.md** - This document (workflow and standards)
3. **docs/architecture/PRINCIPLES.md** - Engineering principles
4. **docs/ARCHITECTURE.md** - System architecture
5. **docs/decisions/** - All Architecture Decision Records
6. **docs/journal/0001-project-foundation.md** - Latest journal entry
7. **Related specification** - For the feature you're implementing

## Development Workflow

### Step 1: Understand Requirements

1. Read the relevant specification in `docs/specifications/`
2. Review related ADRs for architectural context
3. Check the roadmap for dependencies and ordering
4. Read the latest journal entry for current state

### Step 2: Create Journal Entry

Before starting work, create a new journal entry:

```bash
# File: docs/journal/NNNN-description.md
```

Include:
- Date
- Goal
- Scope
- Tasks to complete
- Related documents

### Step 3: Implement

1. Follow coding standards (see below)
2. Write tests alongside implementation
3. Update documentation as you go
4. Keep commits small and focused

### Step 4: Verify

1. Run all tests: `make test`
2. Run linting: `make lint`
3. Run formatting: `make format`
4. Verify documentation is complete

### Step 5: Document

1. Update CHANGELOG.md
2. Update journal entry with completed work
3. Create/update any new ADRs if architectural decisions were made
4. Update related documentation

### Step 6: Commit

Follow conventional commits:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## ADR Workflow

### When to Create an ADR

Create an ADR when:
- Introducing a new framework or library
- Changing architectural patterns
- Making significant design decisions
- Choosing between multiple approaches
- Establishing new conventions

### ADR Process

1. **Identify**: Recognize a decision needs to be made
2. **Research**: Investigate alternatives
3. **Draft**: Create ADR in `docs/decisions/`
4. **Review**: Ensure completeness (Status, Context, Decision, Consequences, Alternatives)
5. **Accept**: Mark status as "Accepted"
6. **Reference**: Link to related documents

### ADR Template

```markdown
# ADR-NNN: Decision Title

## Status

Accepted | Superseded | Deprecated

## Context

What is the issue that we're seeing that is motivating this decision or change?

## Decision

What is the change that we're proposing and/or doing?

## Consequences

### Positive
- Benefit 1
- Benefit 2

### Negative
- Drawback 1
- Drawback 2

### Risks
- Risk 1
- Risk 2

### Mitigations
- Mitigation 1
- Mitigation 2

## Alternatives Considered

### Alternative 1
- **Pros**: ...
- **Cons**: ...
- **Rejection Reason**: ...

## Related Decisions

- [ADR-XXX: Related Decision](ADR-XXX-title.md)

## References

- [Documentation](https://...)
```

## Journal Workflow

### When to Create a Journal Entry

Create a journal entry:
- At the start of each work session
- When beginning a new milestone
- When making significant changes
- When encountering important findings

### Journal Entry Format

```markdown
# Journal Entry NNNN: Description

## Date

YYYY-MM-DD

## Goal

What are you trying to accomplish?

## Scope

What is the scope of this work?

## Tasks

- [ ] Task 1
- [ ] Task 2
- [ ] Task 3

## Work Completed

### Section 1

- Completed item 1
- Completed item 2

## Files Created/Modified

### Created
- `path/to/file`

### Modified
- `path/to/file`

## Decisions Made

- Decision 1
- Decision 2

## Known Limitations

- Limitation 1
- Limitation 2

## Next Recommended Task

What should be done next?

## Related Documents

- [Document](path/to/document)
```

## Coding Standards

### Python (Backend)

- **Style**: PEP 8
- **Line Length**: 88 characters
- **Type Hints**: Required for all function signatures
- **Docstrings**: Google style for all public functions and classes
- **Imports**: Absolute imports, grouped by standard library, third-party, local
- **Naming**:
  - Variables/functions: `snake_case`
  - Classes: `PascalCase`
  - Constants: `UPPER_SNAKE_CASE`

```python
from typing import Optional
from pydantic import BaseModel


class VideoFile(BaseModel):
    """Represents a video file with metadata."""
    
    id: str
    name: str
    path: str
    size_bytes: int
    duration_seconds: Optional[float] = None


def process_video(input_path: str, output_path: str) -> bool:
    """Process a video file and generate output.

    Args:
        input_path: Path to input video file.
        output_path: Path for output video file.

    Returns:
        True if processing successful, False otherwise.

    Raises:
        FileNotFoundError: If input file doesn't exist.
        ValueError: If output path is invalid.
    """
    # Implementation
    pass
```

### TypeScript (Frontend)

- **Style**: ESLint + Prettier
- **Strict Mode**: Enabled
- **Components**: Functional components with hooks
- **Types**: Use interfaces for object shapes
- **Naming**:
  - Variables/functions: `camelCase`
  - Components/interfaces: `PascalCase`
  - Constants: `UPPER_SNAKE_CASE`

```typescript
interface VideoFile {
  id: string;
  name: string;
  path: string;
  sizeBytes: number;
  durationSeconds?: number;
}

interface VideoPlayerProps {
  video: VideoFile;
  onPlay: () => void;
  onPause: () => void;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({ video, onPlay, onPause }) => {
  // Implementation
};

export default VideoPlayer;
```

### General

- **Self-Documenting Code**: Use meaningful names
- **Small Functions**: Single responsibility, < 50 lines
- **No Magic Numbers**: Use named constants
- **Comments**: Only for complex logic
- **DRY**: Don't Repeat Yourself
- **YAGNI**: You Aren't Gonna Need It

## Documentation Standards

### When to Update Documentation

Update documentation when:
- Adding new features
- Changing existing behavior
- Fixing bugs that affect user-facing behavior
- Making architectural decisions
- Changing development workflow

### Documentation Checklist

- [ ] README.md is up to date
- [ ] Related specification is complete
- [ ] ADRs are created for new decisions
- [ ] CHANGELOG.md is updated
- [ ] Journal entry is updated
- [ ] Code comments are clear

### Documentation Style

- Use clear, concise language
- Include code examples where helpful
- Use consistent formatting
- Link to related documents
- Keep documentation close to code

## Repository Conventions

### File Naming

- **Directories**: lowercase with hyphens (e.g., `video-processor`)
- **Python files**: lowercase with underscores (e.g., `video_processor.py`)
- **TypeScript files**: PascalCase for components (e.g., `VideoPlayer.tsx`), camelCase for utilities (e.g., `formatTime.ts`)
- **Configuration files**: lowercase with dots/hyphens (e.g., `tsconfig.json`)
- **Documentation**: UPPERCASE with underscores (e.g., `PROJECT_OVERVIEW.md`)

### Directory Structure

```
VideoTrimmer/
├── frontend/           # Tauri + React frontend
│   ├── src/           # Source code
│   └── src-tauri/     # Tauri (Rust) code
├── backend/            # Python backend
│   ├── src/           # Source code
│   └── tests/         # Test files
├── docs/               # Documentation
│   ├── architecture/  # Architecture docs
│   ├── decisions/     # ADRs
│   ├── journal/       # Session journals
│   ├── specifications/ # Feature specs
│   └── guides/        # Development guides
└── Configuration files
```

### Import Conventions

**Frontend (TypeScript)**:
```typescript
// Absolute imports with @ alias
import { VideoPlayer } from '@/components/VideoPlayer';
import { formatTime } from '@/utils/formatTime';
import type { VideoFile } from '@/types';
```

**Backend (Python)**:
```python
# Relative imports within package
from .models import VideoFile
from .services import VideoProcessor

# Absolute imports for external packages
from fastapi import APIRouter
from pydantic import BaseModel
```

## Dependency Rules

### Adding New Dependencies

Before adding a new dependency:

1. **Is it necessary?** Can the problem be solved without it?
2. **Is it maintained?** Check last update date, open issues
3. **Is it secure?** Check for known vulnerabilities
4. **Is it lightweight?** Avoid large dependencies for small features
5. **Is it documented?** Check documentation quality
6. **Create an ADR**: Document why this dependency was chosen

### Removing Dependencies

Before removing a dependency:

1. **Is it used?** Search for all usages
2. **What's the impact?** Will anything break?
3. **Document removal**: Update CHANGELOG.md

## Review Checklist

Before completing any work, verify:

### Code Quality

- [ ] Code follows coding standards
- [ ] Type hints are used (Python) / Types are defined (TypeScript)
- [ ] Functions are small and focused
- [ ] No magic numbers
- [ ] Meaningful variable/function names

### Testing

- [ ] Unit tests written
- [ ] Tests pass
- [ ] Edge cases covered
- [ ] Error cases tested

### Documentation

- [ ] Code comments are clear
- [ ] Docstrings are complete
- [ ] README is updated (if needed)
- [ ] CHANGELOG is updated
- [ ] Journal entry is updated

### Architecture

- [ ] Follows separation of concerns
- [ ] Business logic is in backend only
- [ ] Frontend is presentation-only
- [ ] No tight coupling between components

## Completion Checklist

Before marking a task complete:

1. **All tests pass**: `make test`
2. **Linting passes**: `make lint`
3. **Formatting correct**: `make format`
4. **Documentation complete**: All related docs updated
5. **Journal updated**: Work is documented
6. **CHANGELOG updated**: Changes are recorded
7. **Commits clean**: Conventional commit format

## Rules for Introducing New Architecture

1. **Create an ADR**: Document the decision
2. **Justify necessity**: Why is this needed?
3. **Consider alternatives**: What else was considered?
4. **Plan for migration**: How will existing code adapt?
5. **Document impact**: What changes are required?

## Rules for Introducing New Dependencies

1. **Create an ADR**: Document the decision
2. **Security check**: No known vulnerabilities
3. **License check**: Compatible with project license
4. **Size check**: Acceptable bundle size
5. **Maintenance check**: Actively maintained

## Rules for Modifying Existing Code

1. **Understand context**: Read related documentation
2. **Check dependencies**: What relies on this code?
3. **Write tests**: Ensure behavior is preserved
4. **Update documentation**: Keep docs in sync
5. **Small changes**: Prefer incremental updates

## Rules for Updating Documentation

1. **Accuracy**: Documentation must reflect reality
2. **Completeness**: Cover all important aspects
3. **Consistency**: Use consistent terminology
4. **Clarity**: Write for your audience
5. **Links**: Connect related documents

## Getting Help

1. **Check documentation**: Start with README.md
2. **Search journal**: Look for similar past work
3. **Review ADRs**: Check architectural decisions
4. **Ask questions**: Document findings for others

## Quick Reference

### Commands

```bash
# Development
make frontend-dev      # Start frontend dev server
make backend-dev       # Start backend dev server

# Testing
make test              # Run all tests
make backend-test      # Run backend tests only

# Code Quality
make lint              # Run linting
make format            # Format code

# Installation
make install           # Install production dependencies
make install-dev       # Install development dependencies
```

### File Locations

| Document | Location |
|----------|----------|
| README | `README.md` |
| Architecture | `docs/ARCHITECTURE.md` |
| ADRs | `docs/decisions/` |
| Journal | `docs/journal/` |
| Specifications | `docs/specifications/` |
| Guides | `docs/guides/` |
| Principles | `docs/architecture/PRINCIPLES.md` |
| Glossary | `docs/GLOSSARY.md` |

---

**Remember**: The repository is the single source of truth. If it's not documented, it doesn't exist.

# Architecture Principles

## Overview

This document defines the mandatory engineering principles for the Video Trimmer project. All code, documentation, and architectural decisions must adhere to these principles.

## Principles

### 1. Single Responsibility Principle (SRP)

**Definition**: Every module, class, or function should have one, and only one, reason to change.

**Why**: 
- Easier to understand and maintain
- Reduces coupling between components
- Simplifies testing
- Makes code more reusable

**Application**:
- Each React component handles one UI concern
- Each Python service handles one business operation
- Each API endpoint handles one request type
- Each module has a clear, focused purpose

**Example**:
```python
# Good: Single responsibility
class VideoAnalyzer:
    """Analyzes video structure and metadata."""
    
    def analyze(self, video_path: str) -> VideoMetadata:
        # Only video analysis logic
        pass

class FramePlanner:
    """Plans frame modifications."""
    
    def plan(self, metadata: VideoMetadata) -> FramePlan:
        # Only frame planning logic
        pass
```

### 2. Separation of Concerns (SoC)

**Definition**: Different parts of a system should handle different responsibilities, with minimal overlap.

**Why**:
- Independent development and testing
- Easier to modify one part without affecting others
- Clear boundaries between components
- Better organization

**Application**:
- **Frontend**: Presentation and user interaction only
- **Backend**: Business logic and data processing
- **API Layer**: Request/response handling
- **Services**: Business orchestration
- **Core**: Domain logic and configuration

**Example**:
```
Frontend (React)     → Display data, handle user input
     ↓ HTTP API
Backend (FastAPI)    → Validate requests, format responses
     ↓ Service calls
Services             → Orchestrate business operations
     ↓ Core calls
Core                 → Domain logic, video processing
```

### 3. Documentation First

**Definition**: Documentation is created before or alongside implementation, not after.

**Why**:
- Forces clear thinking about requirements
- Provides context for implementation decisions
- Enables independent work by different agents
- Creates a permanent record of decisions

**Application**:
- Specifications written before implementation
- ADRs created when making architectural decisions
- Journal entries document work progress
- Code comments explain "why" not "what"

**Example**:
```
1. Write specification (docs/specifications/)
2. Create ADR if needed (docs/decisions/)
3. Implement feature
4. Update documentation
5. Update journal
```

### 4. Specification Before Implementation

**Definition**: Every feature must have a specification document before implementation begins.

**Why**:
- Ensures requirements are clear
- Prevents scope creep
- Enables review before implementation
- Creates accountability

**Application**:
- Create specification in `docs/specifications/`
- Follow naming convention: `NNNN-feature-name.md`
- Include requirements, user stories, acceptance criteria
- Review specification before starting work

**Example**:
```markdown
# Feature: Video Upload

## Requirements
- Support MP4, AVI, MOV formats
- Maximum file size: 2GB
- Progress reporting during upload

## User Stories
As a user, I want to upload a video file so that I can process it.

## Acceptance Criteria
- [ ] File upload works for supported formats
- [ ] Error message shown for unsupported formats
- [ ] Progress bar shows upload status
```

### 5. Explicit Architecture Decisions

**Definition**: All significant architectural decisions are documented as ADRs.

**Why**:
- Creates decision history
- Provides context for future changes
- Prevents revisiting settled decisions
- Enables informed evolution

**Application**:
- Create ADR for new frameworks/libraries
- Create ADR for architectural patterns
- Create ADR for significant design choices
- Include context, decision, consequences, alternatives

**Example**: See [ADR Template](../AI_AGENT_GUIDE.md#adr-template)

### 6. Low Coupling

**Definition**: Components should have minimal knowledge of and dependency on other components.

**Why**:
- Easier to change individual components
- Reduces ripple effects of changes
- Improves testability
- Enables independent deployment

**Application**:
- Use interfaces/abstractions
- Depend on abstractions, not implementations
- Use dependency injection
- Minimize shared state

**Example**:
```python
# Good: Low coupling via abstraction
class VideoProcessor:
    def __init__(self, encoder: VideoEncoder):
        self.encoder = encoder
    
    def process(self, video: VideoFile) -> None:
        self.encoder.encode(video)

# Bad: High coupling
class VideoProcessor:
    def __init__(self):
        self.encoder = FFmpegEncoder()  # Direct dependency
```

### 7. High Cohesion

**Definition**: Related functionality should be grouped together; unrelated functionality should be separated.

**Why**:
- Easier to understand related code
- Reduces complexity
- Improves maintainability
- Better organization

**Application**:
- Group related components together
- Keep related functions in same module
- Organize by feature, not by type
- Use clear directory structure

**Example**:
```
backend/src/
├── api/           # All API endpoints
├── core/          # All business logic
├── models/        # All data models
├── services/      # All business services
└── utils/         # All utility functions
```

### 8. Keep It Simple (KISS)

**Definition**: Choose the simplest solution that works. Avoid unnecessary complexity.

**Why**:
- Easier to understand and maintain
- Fewer bugs
- Faster development
- Better communication

**Application**:
- Start simple, refactor when needed
- Avoid premature optimization
- Use standard patterns
- Write clear, readable code

**Example**:
```python
# Good: Simple and clear
def get_duration(video_path: str) -> float:
    """Get video duration in seconds."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", 
         "format=duration", "-of", "csv=p=0", video_path],
        capture_output=True,
        text=True
    )
    return float(result.stdout.strip())

# Bad: Over-engineered
class VideoDurationExtractor:
    """Extracts video duration using strategy pattern."""
    
    def __init__(self, strategy: DurationStrategy):
        self.strategy = strategy
    
    def extract(self, video_path: str) -> float:
        return self.strategy.extract(video_path)
```

### 9. Avoid Premature Optimization

**Definition**: Don't optimize until you know there's a problem. Measure first, then optimize.

**Why**:
- Optimized code is often harder to read
- May optimize the wrong thing
- Wastes development time
- May introduce bugs

**Application**:
- Write clear, working code first
- Profile to find bottlenecks
- Optimize only when measured
- Document optimization decisions

**Example**:
```python
# Start simple
def process_videos(videos: list[VideoFile]) -> list[Result]:
    return [process_video(v) for v in videos]

# Optimize later if needed (after profiling)
# def process_videos(videos: list[VideoFile]) -> list[Result]:
#     with ThreadPoolExecutor() as executor:
#         return list(executor.map(process_video, videos))
```

### 10. Maintainability First

**Definition**: Code should be written for humans to read and maintain, not just for computers to execute.

**Why**:
- Code is read more than written
- Maintenance is most of software cost
- Reduces onboarding time
- Prevents technical debt

**Application**:
- Clear naming conventions
- Consistent code style
- Comprehensive comments
- Good documentation
- Regular refactoring

**Example**:
```python
# Good: Clear and maintainable
def calculate_frame_difference(frame1: Frame, frame2: Frame) -> float:
    """Calculate the structural similarity between two frames.
    
    Uses SSIM (Structural Similarity Index) to compare frames.
    Returns value between 0 (completely different) and 1 (identical).
    """
    # Convert frames to grayscale for comparison
    gray1 = convert_to_grayscale(frame1)
    gray2 = convert_to_grayscale(frame2)
    
    # Calculate SSIM
    similarity = ssim(gray1, gray2)
    
    return similarity

# Bad: Unclear and unmaintainable
def calc(f1, f2):
    g1 = cvt(f1)
    g2 = cvt(f2)
    return ssim(g1, g2)
```

## Principle Conflicts

When principles conflict, prioritize in this order:

1. **Correctness** - Code must work correctly
2. **Security** - Code must be secure
3. **Maintainability** - Code must be maintainable
4. **Performance** - Code should be efficient
5. **Simplicity** - Code should be simple

## Applying Principles

### Code Review Checklist

- [ ] Does each function have a single responsibility?
- [ ] Are concerns properly separated?
- [ ] Is documentation complete?
- [ ] Are specifications created before implementation?
- [ ] Are architectural decisions documented as ADRs?
- [ ] Is coupling between components minimized?
- [ ] Is related functionality grouped together?
- [ ] Is the solution simple and clear?
- [ ] Is optimization justified by measurements?
- [ ] Is the code easy to maintain?

### Architecture Review Checklist

- [ ] Frontend contains no business logic
- [ ] Backend contains all business logic
- [ ] Components are loosely coupled
- [ ] Each layer has clear responsibilities
- [ ] Communication follows defined protocols
- [ ] Error handling is consistent
- [ ] Security is considered at boundaries

## References

- [Clean Architecture](https://www.amazon.com/Clean-Architecture-Craftsmans-Software-Structure/dp/0134494164)
- [SOLID Principles](https://en.wikipedia.org/wiki/SOLID)
- [DRY Principle](https://en.wikipedia.org/wiki/Don%27t_repeat_yourself)
- [KISS Principle](https://en.wikipedia.org/wiki/KISS_principle)
- [YAGNI](https://en.wikipedia.org/wiki/You_aren%27t_gonna_need_it)

---

**Remember**: Principles are guidelines, not rigid rules. Use judgment to apply them appropriately.

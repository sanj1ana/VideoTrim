# Specification: Frame Planner

---

**Status**: APPROVED  
**Version**: 1.0  
**Author**: AI System Architect  
**Date**: 2026-07-15  
**Required Review**: NO  

---

## 1. Overview

### 1.1 Purpose

The Frame Planner is a backend pipeline component responsible for generating deterministic frame removal plans. It receives video metadata from the Video Analyzer and produces a plan that specifies which frames should be removed from the video.

### 1.2 Goals

1. Generate deterministic frame removal plans based on video metadata
2. Support configurable removal percentages and strategies
3. Distribute frame removals to avoid obvious visual patterns
4. Maintain reproducibility through seed-based randomization
5. Provide clear, actionable output for the Video Encoder

### 1.3 Scope

#### In Scope

- Frame removal planning (current version)
- Deterministic plan generation using seeds
- Adaptive block-based removal distribution
- Configuration validation
- Plan validation
- Error handling and reporting

#### Out of Scope

- Video decoding or encoding
- FFmpeg integration
- File system operations
- Pixel manipulation
- Video format conversion
- Frame duplication (future version)
- Frame insertion (future version)
- Frame swapping (future version)

## 2. Responsibilities

The Frame Planner is responsible for:

1. **Plan Generation**: Creating a frame removal plan based on input metadata
2. **Configuration Validation**: Validating that input configuration is feasible
3. **Deterministic Output**: Producing identical plans for identical inputs with same seed
4. **Removal Distribution**: Distributing frame removals across the video to avoid patterns
5. **Block Management**: Managing adaptive blocks for removal distribution
6. **Plan Validation**: Ensuring generated plans are valid and executable
7. **Error Reporting**: Providing clear error messages for invalid inputs or failures

## 3. Non-Responsibilities

The Frame Planner must NEVER:

1. **Modify Videos**: Does not touch video files
2. **Decode Videos**: Does not read video frames
3. **Encode Videos**: Does not write video files
4. **Access Files**: Does not perform file I/O operations
5. **Manipulate Pixels**: Does not process image data
6. **Communicate with FFmpeg**: Does not spawn or manage FFmpeg processes
7. **Execute Plans**: Does not perform the actual frame removal
8. **Store State**: Does not persist plans to disk (in-memory only)

## 4. Design Principles

### 4.1 Single Responsibility

The Frame Planner has one job: generate frame removal plans. It does not execute plans, validate videos, or manage files.

### 4.2 Determinism

Given identical inputs (video metadata, configuration, seed), the Frame Planner must produce identical output every time. This enables:

- Reproducible results
- Test verification
- Debugging and auditing

### 4.3 Simplicity

The implementation should be straightforward and avoid over-engineering. Prefer clear, readable algorithms over clever optimizations.

### 4.4 Separation of Concerns

The Frame Planner is isolated from other pipeline components. It receives input, produces output, and has no knowledge of how inputs are generated or how outputs are consumed.

### 4.5 Extensibility

The design should allow future addition of new frame mutation strategies (duplication, insertion, swapping) without modifying existing removal logic.

## 5. Input Specification

### 5.1 Video Metadata

The Frame Planner receives video metadata from the Video Analyzer:

| Field | Type | Description |
|-------|------|-------------|
| `total_frames` | integer | Total number of frames in the video |
| `frame_rate` | float | Frames per second |
| `duration_seconds` | float | Video duration in seconds |
| `width` | integer | Video width in pixels |
| `height` | integer | Video height in pixels |
| `codec` | string | Video codec identifier |
| `format` | string | Video container format |

### 5.2 Planner Configuration

| Field | Type | Default | Constraints | Description |
|-------|------|---------|-------------|-------------|
| `removal_percentage` | float | 10.0 | 0.0 < value ≤ 50.0 | Percentage of frames to remove |
| `seed` | integer | None | ≥ 0 | Random seed for deterministic behavior |
| `block_size` | integer | 30 | ≥ 1 | Base block size in frames |
| `min_gap` | integer | 1 | ≥ 0 | Minimum frames between removals |
| `strategy` | string | "distributed" | ["distributed", "random", "uniform"] | Removal distribution strategy |

### 5.3 Input Validation Rules

1. `total_frames` must be > 0
2. `frame_rate` must be > 0
3. `duration_seconds` must be > 0
4. `removal_percentage` must be in range (0.0, 50.0]
5. `seed` must be ≥ 0 (if provided)
6. `block_size` must be ≥ 1
7. `min_gap` must be ≥ 0
8. `min_gap` must be < `block_size`
9. `total_frames` must be sufficient for at least one removal given `min_gap`

## 6. Output Specification

### 6.1 Frame Removal Plan

The Frame Planner produces a Frame Removal Plan:

| Field | Type | Description |
|-------|------|-------------|
| `frames_to_remove` | list[integer] | Sorted list of frame indices to remove |
| `total_frames` | integer | Original total frame count |
| `removal_count` | integer | Number of frames to remove |
| `actual_percentage` | float | Actual removal percentage achieved |
| `seed_used` | integer | Seed used for randomization |
| `strategy_used` | string | Strategy used for distribution |
| `blocks` | list[Block] | Block information (for debugging) |

### 6.2 Block Information

| Field | Type | Description |
|-------|------|-------------|
| `start_frame` | integer | Block start frame index |
| `end_frame` | integer | Block end frame index (exclusive) |
| `frame_count` | integer | Number of frames in block |
| `removals_assigned` | integer | Number of removals assigned to this block |

### 6.3 Output Constraints

1. `frames_to_remove` must be sorted in ascending order
2. All frame indices must be in range [0, total_frames)
3. No duplicate frame indices
4. `removal_count` must equal `len(frames_to_remove)`
5. `actual_percentage` must match `removal_percentage` within 1% when feasible, OR raise `PlanningError` if constraints (e.g., min_gap) prevent achieving requested percentage

## 7. Interface Contract

### 7.1 Function Signature (Conceptual)

```
function plan_frame_removal(
    video_metadata: VideoMetadata,
    config: PlannerConfig
) -> FrameRemovalPlan
```

### 7.2 Preconditions

1. `video_metadata` is valid (all fields present and within constraints)
2. `config` is valid (all fields within constraints)
3. Video has at least 1 frame

### 7.3 Postconditions

1. Returns a valid `FrameRemovalPlan`
2. Plan contains valid frame indices
3. Plan satisfies all output constraints
4. No side effects (no file I/O, no state changes)

### 7.4 Error Conditions

| Condition | Error Type | Description |
|-----------|------------|-------------|
| Invalid metadata | `ValueError` | Metadata fails validation |
| Invalid config | `ValueError` | Configuration fails validation |
| Infeasible removal | `PlanningError` | Cannot remove requested frames given constraints |
| Zero frames | `ValueError` | Video has no frames |

## 8. Internal Components

### 8.1 Component Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      Frame Planner                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Validator  │  │   Block     │  │   Removal           │  │
│  │   (Input)    │  │   Manager   │  │   Distributor       │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│         │                │                    │               │
│         ▼                ▼                    ▼               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Config    │  │   Adaptive  │  │   Random            │  │
│  │   Checker   │  │   Blocks    │  │   Generator         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Input Validator

**Responsibility**: Validate all inputs before processing.

**Checks**:
- Video metadata validity
- Configuration validity
- Feasibility check (can we remove requested frames?)

### 8.3 Block Manager

**Responsibility**: Divide video into blocks for removal distribution.

**Behavior**:
- Creates adaptive blocks based on video length
- Assigns removal quota to each block
- Handles edge cases (short videos, many removals)

### 8.4 Removal Distributor

**Responsibility**: Distribute frame removals within blocks.

**Strategies**:
- **Distributed**: Spread removals evenly across blocks
- **Random**: Random distribution within blocks
- **Uniform**: Fixed interval between removals

### 8.5 Random Generator

**Responsibility**: Provide deterministic random numbers.

**Behavior**:
- Initialized with seed
- Produces reproducible sequences
- Used by Removal Distributor

## 9. Internal Workflow

### 9.1 High-Level Workflow

```
1. Receive input (metadata + config)
2. Validate inputs
3. Check feasibility
4. Initialize random generator with seed
5. Create adaptive blocks
6. Assign removal quotas to blocks
7. Distribute removals within blocks
8. Sort removal indices
9. Build and return plan
```

### 9.2 Detailed Workflow

```
Step 1: Input Validation
  ├─ Validate video_metadata fields
  ├─ Validate config fields
  └─ Check cross-field constraints

Step 2: Feasibility Check
  ├─ Calculate maximum possible removals given min_gap
  ├─ Compare with requested removal count
  └─ Raise error if infeasible

Step 3: Block Creation
  ├─ Calculate number of blocks
  ├─ Determine adaptive block sizes
  └─ Create block list

Step 4: Quota Assignment
  ├─ Calculate total removals needed
  ├─ Distribute quota across blocks proportionally
  └─ Handle remainder (assign to last blocks)

Step 5: Removal Distribution
  ├─ For each block:
  │   ├─ Initialize local random state
  │   ├─ Generate candidate positions
  │   ├─ Apply min_gap constraint
  │   └─ Select removal positions
  └─ Collect all removal positions

Step 6: Plan Assembly
  ├─ Sort removal positions
  ├─ Calculate actual percentage
  ├─ Build block information
  └─ Return complete plan
```

## 10. Data Flow

### 10.1 Input Data Flow

```
Video Analyzer
      │
      ▼
┌─────────────┐
│   Video     │
│  Metadata   │──────┐
└─────────────┘      │
                     ▼
               ┌─────────────┐
               │   Frame     │
               │  Planner    │
               └─────────────┘
                     ▲
                     │
┌─────────────┐      │
│  Planner    │──────┘
│  Config     │
└─────────────┘
      ▲
      │
   User/API
```

### 10.2 Output Data Flow

```
┌─────────────┐
│   Frame     │
│  Planner    │
└─────────────┘
      │
      ▼
┌─────────────┐
│  Frame      │
│  Removal    │──────┐
│  Plan       │      │
└─────────────┘      │
                     ▼
               ┌─────────────┐
               │   Video     │
               │  Encoder    │
               └─────────────┘
```

### 10.3 Internal Data Flow

```
Input → Validation → Block Creation → Quota Assignment → Distribution → Output
         │                                                          │
         └──────────────── Error ───────────────────────────────────┘
```

## 11. Configuration Parameters

### 11.1 removal_percentage

**Type**: float  
**Default**: 10.0  
**Range**: (0.0, 50.0]  
**Description**: Percentage of total frames to remove.

**Constraints**:
- Must be greater than 0.0
- Must be less than or equal to 50.0
- Results in at least 1 frame removal (rounded up)

**Examples**:
- 10.0 → Remove 10% of frames
- 25.5 → Remove 25.5% of frames
- 50.0 → Remove half of all frames

### 11.2 seed

**Type**: integer (optional)  
**Default**: None (random seed generated)  
**Range**: ≥ 0  
**Description**: Random seed for deterministic behavior.

**Behavior**:
- If provided: Plans are reproducible with same seed
- If None: Random seed is generated and included in output

**Use Cases**:
- Testing: Use fixed seed for reproducible tests
- Production: Use None for varied results
- Debugging: Use fixed seed to reproduce issues

### 11.3 block_size

**Type**: integer  
**Default**: 30  
**Range**: ≥ 1  
**Description**: Base size of blocks in frames.

**Behavior**:
- Video is divided into blocks of approximately this size
- Larger blocks allow more global distribution
- Smaller blocks enforce more local distribution

**Constraints**:
- Must be ≥ 1
- Should be ≤ total_frames

### 11.4 min_gap

**Type**: integer  
**Default**: 1  
**Range**: ≥ 0  
**Description**: Minimum number of frames between removals.

**Behavior**:
- Prevents removing consecutive frames
- Maintains visual continuity
- Higher values = more spread out removals

**Constraints**:
- Must be ≥ 0
- Must be < block_size
- Affects maximum possible removal count

### 11.5 strategy

**Type**: string  
**Default**: "distributed"  
**Values**: ["distributed", "random", "uniform"]  
**Description**: Strategy for distributing removals.

**Strategies**:
- **distributed**: Spread removals evenly across blocks (default)
- **random**: Random distribution within blocks
- **uniform**: Fixed interval between removals globally

## 12. Randomization Strategy

### 12.1 Seed Usage

The Frame Planner uses a seed-based random number generator to ensure deterministic behavior.

**Rules**:
1. If seed is provided in config, use it directly
2. If seed is None, generate a random seed
3. The seed used must be included in the output plan
4. The random generator is initialized once per planning operation

### 12.2 Deterministic Behavior

Given identical inputs:
- Same video metadata
- Same configuration
- Same seed

The Frame Planner must produce identical output every time.

**Verification**:
- Plans can be compared by hash or direct comparison
- Tests can verify determinism by running planner twice with same inputs

### 12.3 Random Number Generation

**Algorithm**: Use a deterministic PRNG that produces identical sequences for identical seeds

**Requirements**:
- Must be seeded deterministically
- Must produce uniform distribution
- Must be reproducible

**Usage**:
- Generate block removal positions
- Select within-block positions
- Handle ties and conflicts

### 12.4 Seed Propagation

```
Input Seed
    │
    ▼
┌─────────────┐
│   Random    │
│  Generator  │
└─────────────┘
    │
    ├─► Block Position Selection
    ├─► Within-Block Position Selection
    └─► Tie Breaking
```

## 13. Distribution Strategy

### 13.1 Distributed Strategy (Default)

**Algorithm**:
1. Divide video into adaptive blocks
2. Assign removal quota proportionally to block size
3. Within each block, distribute removals evenly
4. Apply min_gap constraint

**Advantages**:
- Even distribution across video
- Avoids clustering
- Maintains visual quality

**Example**:
```
Video: 100 frames, 10% removal, block_size=30
Blocks: [0-29], [30-59], [60-89], [90-99]
Quotas: 3, 3, 3, 1
Result: Removals spread evenly across blocks
```

### 13.2 Random Strategy

**Algorithm**:
1. Divide video into adaptive blocks
2. Assign removal quota proportionally to block size
3. Within each block, select positions randomly
4. Apply min_gap constraint

**Advantages**:
- Less predictable pattern
- May be better for certain use cases

**Disadvantages**:
- May cluster removals
- May create uneven distribution

### 13.3 Uniform Strategy

**Algorithm**:
1. Calculate interval: total_frames / removal_count
2. Select frames at regular intervals
3. Apply min_gap constraint

**Advantages**:
- Most predictable pattern
- Simplest algorithm

**Disadvantages**:
- May create visible patterns
- Less flexible

### 13.4 Anti-Pattern Rules

Regardless of strategy, the planner must avoid:

1. **Consecutive Removals**: Never remove frames i and i+1 (unless min_gap=0)
2. **Clustering**: Avoid more than 3 removals in any window of 10 frames
3. **Edge Bias**: Don't cluster removals at start or end of video
4. **Periodic Patterns**: Avoid removals at exact intervals that create visible patterns

## 14. Adaptive Block Strategy

### 14.1 Why Adaptive Blocks

Fixed-size blocks have problems:

1. **Edge Effects**: Last block may be very small
2. **Uneven Distribution**: Small videos get poor distribution
3. **Inflexibility**: Can't adapt to video characteristics

Adaptive blocks solve these problems by adjusting block sizes based on video length.

### 14.2 Adaptive Block Algorithm

```
Given:
  total_frames: N
  block_size: B (base size)
  removal_count: R

Calculate:
  num_blocks = ceil(N / B)
  
  If num_blocks < 2:
    Use single block (entire video)
  Else:
    Adjust block sizes to be approximately equal
    Distribute remainder frames across first blocks
```

### 14.3 Block Size Adjustment

```
base_size = total_frames / num_blocks
remainder = total_frames % num_blocks

For block i (0-indexed):
  if i < remainder:
    block_size = base_size + 1
  else:
    block_size = base_size
```

### 14.4 Block Quota Assignment

```
total_removals = R

For each block:
  block_quota = round(block_removals * (block_size / total_frames))
  
Adjust for rounding:
  diff = total_removals - sum(quotas)
  Distribute diff across blocks (add to first blocks)
```

### 14.5 Short Video Handling

For videos shorter than 2 * block_size:

1. Use single block (entire video)
2. Distribute removals within single block
3. Apply min_gap constraint normally

## 15. Retry Strategy

### 15.1 When to Retry

The planner retries when:

1. **Constraint Conflict**: min_gap prevents placing all removals in a block
2. **Position Collision**: Random selection picks same position twice
3. **Block Overflow**: Block quota can't be satisfied

### 15.2 Retry Limits

**Max retries per block**: 100  
**Max total retries**: 1000  

### 15.3 Retry Behavior

```
For each block:
  attempts = 0
  while removals_placed < block_quota:
    if attempts >= max_retries_per_block:
      raise PlanningError("Cannot satisfy constraints")
    
    select random position
    if position valid (no min_gap conflict):
      place removal
      attempts = 0  # Reset on success
    else:
      attempts += 1
```

### 15.4 Failure Handling

If retries exhausted:

1. Log the failure with context
2. Raise `PlanningError` with:
   - Block information
   - Attempt count
   - Constraint details
   - Suggested fix (reduce removal_percentage or min_gap)

## 16. Validation Rules

### 16.1 Input Validation

| Rule | Field | Condition | Error |
|------|-------|-----------|-------|
| V1 | total_frames | > 0 | "Video has no frames" |
| V2 | frame_rate | > 0 | "Invalid frame rate" |
| V3 | duration_seconds | > 0 | "Invalid duration" |
| V4 | removal_percentage | 0.0 < value ≤ 50.0 | "Invalid removal percentage" |
| V5 | seed | ≥ 0 or None | "Invalid seed" |
| V6 | block_size | ≥ 1 | "Invalid block size" |
| V7 | min_gap | ≥ 0 | "Invalid min_gap" |
| V8 | min_gap | < block_size | "min_gap must be less than block_size" |

### 16.2 Feasibility Validation

| Rule | Condition | Error |
|------|-----------|-------|
| F1 | removal_count ≤ max_possible_removals | "Cannot remove requested frames given min_gap" |
| F2 | total_frames ≥ min_gap + 1 | "Video too short for min_gap" |

### 16.3 Output Validation

| Rule | Field | Condition | Error |
|------|-------|-----------|-------|
| O1 | frames_to_remove | Sorted ascending | Internal error |
| O2 | frames_to_remove | All in [0, total_frames) | Internal error |
| O3 | frames_to_remove | No duplicates | Internal error |
| O4 | removal_count | == len(frames_to_remove) | Internal error |

## 17. Constraints

### 17.1 Invariants

The following must always be true:

1. **Frame Range**: All removal indices are in [0, total_frames)
2. **No Duplicates**: No frame is marked for removal twice
3. **Sorted Order**: Removal indices are in ascending order
4. **Gap Respect**: Consecutive removals have at least min_gap frames between them
5. **Count Match**: removal_count equals actual number of removals

### 17.2 Invalid Configurations

| Configuration | Reason | Resolution |
|---------------|--------|------------|
| removal_percentage = 0.0 | No frames to remove | Use percentage > 0.0 |
| removal_percentage > 50.0 | Too many removals | Use percentage ≤ 50.0 |
| min_gap ≥ block_size | No room for removals | Reduce min_gap |
| block_size > total_frames | Block larger than video | Reduce block_size |
| total_frames = 0 | No video | Provide valid video |

### 17.3 Impossible Removals

| Scenario | Reason | Resolution |
|----------|--------|------------|
| 100 frames, 50% removal, min_gap=2 | Can only remove ~33 frames | Reduce percentage or min_gap |
| 10 frames, 30% removal, min_gap=5 | Can only remove 1-2 frames | Reduce min_gap |
| 1 frame, any removal | Must remove 1 frame, no gap possible | Allow min_gap=0 |

### 17.4 Empty Inputs

| Scenario | Behavior |
|----------|----------|
| total_frames = 0 | Raise ValueError |
| removal_percentage = 0.0 | Raise ValueError |
| config = None | Raise ValueError |
| metadata = None | Raise ValueError |

## 18. Failure Conditions

### 18.1 Validation Failures

| Failure | Cause | Recovery |
|---------|-------|----------|
| Invalid metadata | Analyzer provided bad data | Reject input, return error |
| Invalid config | User provided bad config | Reject input, return error |
| Infeasible removal | Constraints conflict | Suggest config adjustment |

### 18.2 Planning Failures

| Failure | Cause | Recovery |
|---------|-------|----------|
| Retry exhaustion | Constraints too tight | Reduce min_gap or percentage |
| Block overflow | Block quota impossible | Adjust block size |
| Internal error | Bug in planner | Log error, raise exception |

### 18.3 Resource Failures

| Failure | Cause | Recovery |
|---------|-------|----------|
| Memory exhaustion | Video too large | Not expected (planner is lightweight) |
| Timeout | Infinite loop | Should not happen with retry limits |

## 19. Edge Cases

### 19.1 Single Frame Video

**Input**: total_frames = 1  
**Behavior**: Remove 1 frame if percentage > 0  
**Result**: frames_to_remove = [0]

### 19.2 Two Frame Video

**Input**: total_frames = 2, min_gap = 0  
**Behavior**: Can remove 1 or 2 frames  
**Result**: Depends on percentage

**Input**: total_frames = 2, min_gap = 1  
**Behavior**: Can only remove 1 frame  
**Result**: Remove frame 0 or 1

### 19.3 Very Short Video

**Input**: total_frames = 10, removal_percentage = 50.0, min_gap = 0  
**Behavior**: Remove 5 frames  
**Result**: frames_to_remove = [0, 2, 4, 6, 8] (distributed)

### 19.4 Very Long Video

**Input**: total_frames = 1,000,000, removal_percentage = 10.0  
**Behavior**: Remove 100,000 frames  
**Result**: Distributed across many blocks

### 19.5 High Removal Percentage

**Input**: removal_percentage = 50.0  
**Behavior**: Remove half of all frames  
**Result**: Maximum removal allowed

### 19.6 Zero min_gap

**Input**: min_gap = 0  
**Behavior**: Can remove consecutive frames  
**Result**: More flexible distribution

### 19.7 Large min_gap

**Input**: min_gap = 100, total_frames = 200, removal_percentage = 10.0  
**Behavior**: Very few removals possible  
**Result**: May raise infeasible error

### 19.8 Exact Division

**Input**: total_frames = 100, block_size = 10  
**Behavior**: Perfect block division  
**Result**: 10 blocks of 10 frames each

### 19.9 Uneven Division

**Input**: total_frames = 105, block_size = 10  
**Behavior**: 11 blocks, last block has 5 frames  
**Result**: Adaptive block sizes

### 19.10 Single Block

**Input**: total_frames = 20, block_size = 30  
**Behavior**: Single block (entire video)  
**Result**: All removals in one block

## 20. Error Handling

### 20.1 Error Types

| Error Type | When to Raise | Example Message |
|------------|---------------|-----------------|
| ValueError | Invalid input | "Video has no frames" |
| PlanningError | Planning failure | "Cannot satisfy constraints" |
| InternalError | Bug detected | "Internal: duplicate frame index" |

### 20.2 Error Messages

**Format**: `[Error Type]: [Description] - [Context]`

**Examples**:
- `ValueError: Video has no frames - total_frames=0`
- `PlanningError: Cannot satisfy constraints - requested=100, max_possible=50, min_gap=5`
- `InternalError: duplicate frame index - index=42`

### 20.3 Error Recovery

The Frame Planner does not recover from errors. It:

1. Validates inputs thoroughly before processing
2. Raises clear errors when validation fails
3. Does not attempt to "fix" invalid inputs
4. Does not return partial results

### 20.4 Error Context

All errors must include:

1. Error type
2. Description
3. Relevant parameter values
4. Suggested fix (if applicable)

## 21. Data Structures

### 21.1 Video Metadata (Input)

```
VideoMetadata:
  total_frames: integer
  frame_rate: float
  duration_seconds: float
  width: integer
  height: integer
  codec: string
  format: string
```

### 21.2 Planner Configuration (Input)

```
PlannerConfig:
  removal_percentage: float
  seed: integer (optional)
  block_size: integer
  min_gap: integer
  strategy: string
```

### 21.3 Block (Internal)

```
Block:
  start_frame: integer
  end_frame: integer
  frame_count: integer
  removals_assigned: integer
```

### 21.4 Frame Removal Plan (Output)

```
FrameRemovalPlan:
  frames_to_remove: list[integer]
  total_frames: integer
  removal_count: integer
  actual_percentage: float
  seed_used: integer
  strategy_used: string
  blocks: list[Block]
```

## 22. Sequence Diagram

### 22.1 Successful Planning

```
┌──────────┐          ┌─────────────┐          ┌─────────────┐
│  Caller  │          │  Validator  │          │  Planner    │
└────┬─────┘          └──────┬──────┘          └──────┬──────┘
     │                       │                        │
     │ plan(metadata, config)│                        │
     │───────────────────────►                        │
     │                       │                        │
     │                       │ validate(metadata)     │
     │                       │───────────────────────►│
     │                       │                        │
     │                       │      valid             │
     │                       │◄───────────────────────│
     │                       │                        │
     │                       │ validate(config)       │
     │                       │───────────────────────►│
     │                       │                        │
     │                       │      valid             │
     │                       │◄───────────────────────│
     │                       │                        │
     │                       │ check_feasibility()    │
     │                       │───────────────────────►│
     │                       │                        │
     │                       │      feasible          │
     │                       │◄───────────────────────│
     │                       │                        │
     │                       │ create_blocks()        │
     │                       │───────────────────────►│
     │                       │                        │
     │                       │      blocks            │
     │                       │◄───────────────────────│
     │                       │                        │
     │                       │ distribute_removals()  │
     │                       │───────────────────────►│
     │                       │                        │
     │                       │      plan              │
     │                       │◄───────────────────────│
     │                       │                        │
     │      FrameRemovalPlan │                        │
     │◄──────────────────────│                        │
     │                       │                        │
```

### 22.2 Validation Failure

```
┌──────────┐          ┌─────────────┐
│  Caller  │          │  Planner    │
└────┬─────┘          └──────┬──────┘
     │                       │
     │ plan(metadata, config)│
     │───────────────────────►
     │                       │
     │                       │ validate(metadata)
     │                       │
     │                       │ INVALID
     │                       │
     │      ValueError       │
     │◄──────────────────────│
     │                       │
```

## 23. Workflow Diagram

### 23.1 Complete Planning Workflow

```
START
  │
  ▼
┌─────────────────┐
│ Receive Input   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ Validate Input  │────►│ Raise ValueError │
└────────┬────────┘     └─────────────────┘
         │ (valid)
         ▼
┌─────────────────┐     ┌─────────────────┐
│ Check Feasibility│────►│Raise PlanError  │
└────────┬────────┘     └─────────────────┘
         │ (feasible)
         ▼
┌─────────────────┐
│ Init RNG        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Create Blocks   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Assign Quotas   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ Distribute      │────►│ Retry (max 100) │
│ Removals        │     └─────────────────┘
└────────┬────────┘
         │ (success)
         ▼
┌─────────────────┐
│ Sort Indices    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Build Plan      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Return Plan     │
└────────┬────────┘
         │
        END
```

## 24. State Diagram

The Frame Planner is stateless. Each planning operation is independent.

```
┌─────────────────┐
│     IDLE        │
│ (No state)      │
└────────┬────────┘
         │ plan() called
         ▼
┌─────────────────┐
│   PLANNING      │
│ (In progress)   │
└────────┬────────┘
         │
         ├─ Success ──► Return Plan
         │
         └─ Failure ──► Raise Error
```

## 25. Algorithm Description

### 25.1 Main Algorithm

```
1. INPUT: video_metadata, config
2. Validate all inputs
3. Check if removal is feasible given constraints
4. Initialize random number generator with seed
5. Calculate number of blocks: num_blocks = ceil(total_frames / block_size)
6. If num_blocks < 2:
   a. Use single block (entire video)
   b. Go to step 8
7. Create adaptive blocks:
   a. base_size = total_frames / num_blocks
   b. remainder = total_frames % num_blocks
   c. For each block i:
      - if i < remainder: size = base_size + 1
      - else: size = base_size
8. Calculate removal quota for each block:
   a. quota_i = round(removal_count * (block_size_i / total_frames))
   b. Adjust for rounding errors
9. For each block:
   a. Generate candidate positions within block
   b. Filter by min_gap constraint
   c. Select positions randomly
   d. Add to removal list
10. Sort removal list
11. Calculate actual percentage
12. Build and return plan
```

### 25.2 Block Distribution Algorithm

```
INPUT: block, quota, min_gap, rng
OUTPUT: list of removal positions

1. candidates = []
2. for frame in range(block.start, block.end):
   a. Check if frame violates min_gap with any existing candidate
   b. If not, add to candidates
3. If len(candidates) < quota:
   a. Retry with different random selections
   b. If retries exhausted, raise error
4. Select quota positions from candidates using rng
5. Return selected positions
```

### 25.3 Min-Gap Enforcement

```
INPUT: position, existing_positions, min_gap
OUTPUT: boolean (valid or not)

1. For each existing in existing_positions:
   a. If abs(position - existing) <= min_gap:
      Return False
2. Return True
```

## 26. Pseudocode

### 26.1 Main Function

```
function plan_frame_removal(metadata, config):
    # Validation
    validate_metadata(metadata)
    validate_config(config)
    
    # Extract parameters
    total_frames = metadata.total_frames
    removal_pct = config.removal_percentage
    seed = config.seed or generate_random_seed()
    block_size = config.block_size
    min_gap = config.min_gap
    strategy = config.strategy
    
    # Calculate removals needed
    removal_count = ceil(total_frames * removal_pct / 100)
    
    # Check feasibility
    max_possible = calculate_max_removals(total_frames, min_gap)
    if removal_count > max_possible:
        raise PlanningError("Cannot remove requested frames")
    
    # Initialize RNG
    rng = initialize_rng(seed)
    
    # Create blocks
    blocks = create_adaptive_blocks(total_frames, block_size)
    
    # Assign quotas
    quotas = assign_quotas(blocks, removal_count)
    
    # Distribute removals
    all_removals = []
    for block, quota in zip(blocks, quotas):
        removals = distribute_in_block(block, quota, min_gap, rng)
        all_removals.extend(removals)
    
    # Sort and build plan
    all_removals.sort()
    plan = build_plan(all_removals, metadata, config, seed)
    
    return plan
```

### 26.2 Block Creation

```
function create_adaptive_blocks(total_frames, block_size):
    num_blocks = ceil(total_frames / block_size)
    
    if num_blocks < 2:
        return [Block(0, total_frames)]
    
    base_size = total_frames / num_blocks
    remainder = total_frames % num_blocks
    
    blocks = []
    start = 0
    for i in range(num_blocks):
        size = base_size + (1 if i < remainder else 0)
        blocks.append(Block(start, start + size))
        start += size
    
    return blocks
```

### 26.3 Quota Assignment

```
function assign_quotas(blocks, total_removals):
    total_frames = sum(b.frame_count for b in blocks)
    quotas = []
    
    for block in blocks:
        quota = round(total_removals * (block.frame_count / total_frames))
        quotas.append(quota)
    
    # Adjust for rounding (clamp to minimum 0)
    diff = total_removals - sum(quotas)
    for i in range(abs(diff)):
        if diff > 0:
            quotas[i] += 1
        elif quotas[i] > 0:
            quotas[i] -= 1
    
    return quotas
```

### 26.4 Block Distribution

```
function distribute_in_block(block, quota, min_gap, rng):
    if quota == 0:
        return []
    
    candidates = []
    for frame in range(block.start, block.end):
        if is_valid_position(frame, candidates, min_gap):
            candidates.append(frame)
    
    if len(candidates) < quota:
        raise PlanningError("Block cannot satisfy constraints")
    
    # Select using RNG
    selected = rng.sample(candidates, quota)
    return selected
```

## 27. Complexity Analysis

### 27.1 Time Complexity

**Overall**: O(N) where N = total_frames

**Breakdown**:
- Input validation: O(1)
- Block creation: O(B) where B = number of blocks ≈ N/block_size
- Quota assignment: O(B)
- Removal distribution: O(N) in worst case
- Sorting: O(R log R) where R = removal_count
- **Total**: O(N + R log R) ≈ O(N) since R ≤ N/2

### 27.2 Space Complexity

**Overall**: O(N) where N = total_frames

**Breakdown**:
- Block list: O(B) where B = number of blocks
- Removal list: O(R) where R = removal_count
- Candidate list: O(N) in worst case (single block)
- **Total**: O(N)

### 27.3 Optimization Notes

- For large videos (>1M frames), candidate generation may be optimized
- Block-based approach reduces memory for distributed strategy
- Sorting is the bottleneck for large removal counts

## 28. Future Extension Points

### 28.1 New Mutation Strategies

The design supports adding new strategies without modifying existing code:

```
Current: Frame Removal
Future:  Frame Duplication
         Frame Insertion
         Frame Swapping
```

**Extension Approach**:
- Define abstract MutationPlanner interface
- Implement FrameRemovalPlanner (this spec)
- Future: Implement FrameDuplicationPlanner, etc.
- Pipeline selects planner based on configuration

### 28.2 New Distribution Strategies

Current strategies: distributed, random, uniform

**Future strategies**:
- Content-aware distribution (requires frame analysis)
- Scene-boundary-aware distribution
- Motion-aware distribution

**Extension Approach**:
- Add new strategy to strategy enum
- Implement distribution function
- Update strategy selection logic

### 28.3 New Block Strategies

Current: Adaptive blocks based on frame count

**Future strategies**:
- Scene-based blocks
- Content-based blocks
- Fixed-size blocks (legacy support)

**Extension Approach**:
- Add block_strategy parameter
- Implement block creation function
- Update block creation logic

### 28.4 Configuration Extensions

**Future parameters**:
- `max_cluster_size`: Limit removals in any window
- `edge_exclusion`: Frames to exclude at video edges
- `priority_frames`: Frames that should not be removed
- `weight_map`: Per-frame removal probability

## 29. Test Strategy

### 29.1 Unit Tests

| Test Category | Description | Example |
|---------------|-------------|---------|
| Validation | Test input validation | Invalid metadata, invalid config |
| Block Creation | Test adaptive blocks | Various video lengths |
| Quota Assignment | Test quota distribution | Even/uneven divisions |
| Distribution | Test removal distribution | All strategies |
| Determinism | Test reproducibility | Same seed, same output |
| Edge Cases | Test edge conditions | Single frame, zero gap |
| Error Handling | Test error conditions | Infeasible removals |

### 29.2 Integration Tests

| Test | Description |
|------|-------------|
| Full Pipeline | Test with Video Analyzer output |
| Encoder Input | Verify plan is valid for Video Encoder |
| Round Trip | Generate plan, verify structure |

### 29.3 Property-Based Tests

| Property | Description |
|----------|-------------|
| Determinism | Same inputs → same output |
| Valid Indices | All indices in valid range |
| No Duplicates | No duplicate indices |
| Gap Respect | min_gap constraint satisfied |
| Count Match | removal_count matches actual |

### 29.4 Performance Tests

| Test | Description |
|------|-------------|
| Large Video | 1M+ frames |
| High Removal | 50% removal rate |
| Many Blocks | Small block size |

### 29.5 Test Coverage Target

- **Unit Tests**: > 90% line coverage
- **Integration Tests**: All major workflows
- **Edge Cases**: All documented edge cases

## 30. Acceptance Criteria

### 30.1 Functional Criteria

| ID | Criterion | Verification |
|----|-----------|--------------|
| AC1 | Plan contains valid frame indices | Unit test |
| AC2 | Plan is deterministic with same seed | Property test |
| AC3 | Plan respects min_gap constraint | Unit test |
| AC4 | Plan removes correct percentage (±1%) OR raises PlanningError if infeasible | Unit test |
| AC5 | Plan handles all documented edge cases | Edge case tests |
| AC6 | Plan raises errors for invalid inputs | Validation tests |
| AC7 | Plan raises errors for infeasible constraints | Error tests |

### 30.2 Non-Functional Criteria

| ID | Criterion | Verification |
|----|-----------|--------------|
| NF1 | Planning completes in linear time | Performance test |
| NF2 | Memory usage scales linearly | Memory test |
| NF3 | Code coverage > 90% | Coverage report |
| NF4 | No external dependencies | Dependency check |
| NF5 | All functions have docstrings | Code review |

### 30.3 Quality Criteria

| ID | Criterion | Verification |
|----|-----------|--------------|
| QC1 | Code follows language style conventions | Linting |
| QC2 | All functions have type hints | Type checking |
| QC3 | Documentation is complete | Review |
| QC4 | Error messages are clear | Review |

## 31. Examples

### 31.1 Example 1: Simple Case

**Input**:
```
metadata:
  total_frames: 100
  frame_rate: 30.0
  duration_seconds: 3.33

config:
  removal_percentage: 10.0
  seed: 42
  block_size: 30
  min_gap: 1
  strategy: distributed
```

**Output**:
```
plan:
  frames_to_remove: [5, 15, 25, 35, 45, 55, 65, 75, 85, 95]
  total_frames: 100
  removal_count: 10
  actual_percentage: 10.0
  seed_used: 42
  strategy_used: distributed
  blocks:
    - {start: 0, end: 25, frame_count: 25, removals: 2}
    - {start: 25, end: 50, frame_count: 25, removals: 3}
    - {start: 50, end: 75, frame_count: 25, removals: 3}
    - {start: 75, end: 100, frame_count: 25, removals: 2}
```

### 31.2 Example 2: Short Video

**Input**:
```
metadata:
  total_frames: 10
  frame_rate: 30.0
  duration_seconds: 0.33

config:
  removal_percentage: 20.0
  seed: 123
  block_size: 30
  min_gap: 0
  strategy: distributed
```

**Output**:
```
plan:
  frames_to_remove: [2, 5]
  total_frames: 10
  removal_count: 2
  actual_percentage: 20.0
  seed_used: 123
  strategy_used: distributed
  blocks:
    - {start: 0, end: 10, frame_count: 10, removals: 2}
```

### 31.3 Example 3: High Removal

**Input**:
```
metadata:
  total_frames: 100
  frame_rate: 24.0
  duration_seconds: 4.17

config:
  removal_percentage: 50.0
  seed: 999
  block_size: 20
  min_gap: 0
  strategy: uniform
```

**Output**:
```
plan:
  frames_to_remove: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, ...]
  total_frames: 100
  removal_count: 50
  actual_percentage: 50.0
  seed_used: 999
  strategy_used: uniform
  blocks:
    - {start: 0, end: 20, frame_count: 20, removals: 10}
    - {start: 20, end: 40, frame_count: 20, removals: 10}
    - {start: 40, end: 60, frame_count: 20, removals: 10}
    - {start: 60, end: 80, frame_count: 20, removals: 10}
    - {start: 80, end: 100, frame_count: 20, removals: 10}
```

### 31.4 Example 4: Large Gap

**Input**:
```
metadata:
  total_frames: 100
  frame_rate: 30.0
  duration_seconds: 3.33

config:
  removal_percentage: 10.0
  seed: 42
  block_size: 50
  min_gap: 10
  strategy: distributed
```

**Output**:
```
ERROR: PlanningError
message: "Cannot achieve 10% removal with min_gap=10. Maximum possible removals: 9 (9.0%). Suggested: Reduce removal_percentage to 9.0 or reduce min_gap."
```

### 31.5 Example 5: Random Strategy

**Input**:
```
metadata:
  total_frames: 50
  frame_rate: 25.0
  duration_seconds: 2.0

config:
  removal_percentage: 15.0
  seed: 777
  block_size: 25
  min_gap: 1
  strategy: random
```

**Output**:
```
plan:
  frames_to_remove: [3, 12, 18, 29, 33, 38, 41, 47]
  total_frames: 50
  removal_count: 8
  actual_percentage: 16.0
  seed_used: 777
  strategy_used: random
  blocks:
    - {start: 0, end: 25, frame_count: 25, removals: 4}
    - {start: 25, end: 50, frame_count: 25, removals: 4}
```

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 0.1 | 2026-07-15 | AI System Architect | Initial draft |

---

## Related Documents

- [Architecture Overview](../ARCHITECTURE.md)
- [ADR-003: Video Engine](../decisions/ADR-003-video-engine.md)
- [Glossary](../GLOSSARY.md)
- [AI Agent Guide](../AI_AGENT_GUIDE.md)

"""Frame Planner module — generates deterministic frame removal plans."""

from .block_generator import assign_quotas, create_adaptive_blocks
from .distribution import (
    distribute_in_block,
    distribute_strategy_distributed,
    distribute_strategy_random,
    distribute_strategy_uniform,
    initialize_rng,
    is_valid_position,
)
from .errors import PlanningError, ValidationError
from .models import (
    Block,
    FrameRemovalPlan,
    PlannerConfig,
    Strategy,
    VideoMetadata,
)
from .planner import plan_removal
from .validator import (
    calculate_max_removals,
    validate_config,
    validate_feasibility,
    validate_metadata,
)

__all__ = [
    "Block",
    "FrameRemovalPlan",
    "PlanningError",
    "PlannerConfig",
    "Strategy",
    "ValidationError",
    "VideoMetadata",
    "assign_quotas",
    "calculate_max_removals",
    "create_adaptive_blocks",
    "distribute_in_block",
    "distribute_strategy_distributed",
    "distribute_strategy_random",
    "distribute_strategy_uniform",
    "initialize_rng",
    "is_valid_position",
    "plan_removal",
    "validate_config",
    "validate_feasibility",
    "validate_metadata",
]

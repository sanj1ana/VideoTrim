"""Integration tests for the Frame Planner orchestrator.

Tests the complete planning pipeline end-to-end:
    validate → feasibility → blocks → quotas → distribute → plan

Covers all three strategies, deterministic output, invalid inputs,
infeasible requests, and documented edge cases.
"""

import pytest
from pydantic import ValidationError as PydanticValidationError

from src.frame_planner.errors import PlanningError, ValidationError
from src.frame_planner.models import (
    FrameRemovalPlan,
    PlannerConfig,
    Strategy,
    VideoMetadata,
)
from src.frame_planner.planner import plan_removal

# ── Helpers ────────────────────────────────────────────────────────────


def _make_metadata(
    total_frames: int = 100,
    frame_rate: float = 30.0,
    duration_seconds: float = 3.33,
    width: int = 1920,
    height: int = 1080,
    codec: str = "h264",
    fmt: str = "mp4",
) -> VideoMetadata:
    """Create VideoMetadata with sensible defaults."""
    return VideoMetadata(
        total_frames=total_frames,
        frame_rate=frame_rate,
        duration_seconds=duration_seconds,
        width=width,
        height=height,
        codec=codec,
        format=fmt,
    )


def _make_config(
    removal_percentage: float = 10.0,
    seed: int = 42,
    block_size: int = 30,
    min_gap: int = 1,
    strategy: Strategy = Strategy.DISTRIBUTED,
) -> PlannerConfig:
    """Create PlannerConfig with sensible defaults."""
    return PlannerConfig(
        removal_percentage=removal_percentage,
        seed=seed,
        block_size=block_size,
        min_gap=min_gap,
        strategy=strategy,
    )


def _assert_valid_plan(plan: FrameRemovalPlan, min_gap: int) -> None:
    """Assert all output constraints from Specification Section 16.3."""
    # O1: Sorted ascending
    assert plan.frames_to_remove == sorted(plan.frames_to_remove)

    # O2: All in [0, total_frames)
    for idx in plan.frames_to_remove:
        assert 0 <= idx < plan.total_frames, (
            f"Frame {idx} out of range [0, {plan.total_frames})"
        )

    # O3: No duplicates
    assert len(plan.frames_to_remove) == len(set(plan.frames_to_remove))

    # O4: Count match
    assert plan.removal_count == len(plan.frames_to_remove)

    # Min-gap constraint
    for i in range(1, len(plan.frames_to_remove)):
        gap = plan.frames_to_remove[i] - plan.frames_to_remove[i - 1]
        assert gap > min_gap, (
            f"Gap {gap} between frames {plan.frames_to_remove[i - 1]} "
            f"and {plan.frames_to_remove[i]} violates min_gap={min_gap}"
        )

    # Blocks debug info present
    assert len(plan.blocks) > 0
    for block in plan.blocks:
        assert block.frame_count >= 0
        assert block.removals_assigned >= 0


# ── Complete Planning Flow ─────────────────────────────────────────────


class TestCompletePlanningFlow:
    """End-to-end tests for the full planning pipeline."""

    def test_basic_distributed_flow(self):
        """Plan with distributed strategy produces valid output."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42)
        plan = plan_removal(meta, cfg)

        assert isinstance(plan, FrameRemovalPlan)
        assert plan.total_frames == 100
        assert plan.removal_count >= 1
        assert plan.strategy_used == "distributed"
        assert plan.seed_used == 42
        _assert_valid_plan(plan, min_gap=1)

    def test_plan_has_correct_percentage(self):
        """Actual percentage is close to requested when feasible."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42, min_gap=0)
        plan = plan_removal(meta, cfg)

        # With min_gap=0, should get close to 10%
        assert abs(plan.actual_percentage - 10.0) <= 1.0

    def test_plan_blocks_cover_all_frames(self):
        """Block coverage spans the entire video without gaps."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config()
        plan = plan_removal(meta, cfg)

        # First block starts at 0
        assert plan.blocks[0].start_frame == 0
        # Last block ends at total_frames
        assert plan.blocks[-1].end_frame == meta.total_frames
        # No gaps between blocks
        for i in range(1, len(plan.blocks)):
            assert plan.blocks[i].start_frame == plan.blocks[i - 1].end_frame

    def test_plan_quotas_sum_to_removal_count(self):
        """Sum of block quotas equals total removal count."""
        meta = _make_metadata(total_frames=200)
        cfg = _make_config(removal_percentage=15.0, seed=99)
        plan = plan_removal(meta, cfg)

        quota_sum = sum(b.removals_assigned for b in plan.blocks)
        assert quota_sum == plan.removal_count


# ── Strategy Tests ─────────────────────────────────────────────────────


class TestDistributedStrategy:
    """Tests for distributed strategy orchestration."""

    def test_distributed_basic(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(
            removal_percentage=10.0, seed=42, strategy=Strategy.DISTRIBUTED
        )
        plan = plan_removal(meta, cfg)

        assert plan.strategy_used == "distributed"
        _assert_valid_plan(plan, min_gap=1)

    def test_distributed_with_large_gap(self):
        meta = _make_metadata(total_frames=300)
        cfg = _make_config(
            removal_percentage=5.0, seed=77, min_gap=5, strategy=Strategy.DISTRIBUTED
        )
        plan = plan_removal(meta, cfg)

        _assert_valid_plan(plan, min_gap=5)

    def test_distributed_high_removal(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(
            removal_percentage=30.0, seed=123, min_gap=0, strategy=Strategy.DISTRIBUTED
        )
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 30
        _assert_valid_plan(plan, min_gap=0)


class TestRandomStrategy:
    """Tests for random strategy orchestration."""

    def test_random_basic(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42, strategy=Strategy.RANDOM)
        plan = plan_removal(meta, cfg)

        assert plan.strategy_used == "random"
        _assert_valid_plan(plan, min_gap=1)

    def test_random_different_seeds_differ(self):
        meta = _make_metadata(total_frames=200)
        cfg_a = _make_config(removal_percentage=10.0, seed=42, strategy=Strategy.RANDOM)
        cfg_b = _make_config(removal_percentage=10.0, seed=99, strategy=Strategy.RANDOM)

        plan_a = plan_removal(meta, cfg_a)
        plan_b = plan_removal(meta, cfg_b)

        # Different seeds should (very likely) produce different plans
        assert plan_a.frames_to_remove != plan_b.frames_to_remove

    def test_random_with_zero_gap(self):
        meta = _make_metadata(total_frames=50)
        cfg = _make_config(
            removal_percentage=20.0, seed=42, min_gap=0, strategy=Strategy.RANDOM
        )
        plan = plan_removal(meta, cfg)

        _assert_valid_plan(plan, min_gap=0)


class TestUniformStrategy:
    """Tests for uniform strategy orchestration."""

    def test_uniform_basic(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42, strategy=Strategy.UNIFORM)
        plan = plan_removal(meta, cfg)

        assert plan.strategy_used == "uniform"
        _assert_valid_plan(plan, min_gap=1)

    def test_uniform_high_rate(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(
            removal_percentage=50.0, seed=42, min_gap=0, strategy=Strategy.UNIFORM
        )
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 50
        _assert_valid_plan(plan, min_gap=0)

    def test_uniform_single_removal(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=1.0, seed=42, strategy=Strategy.UNIFORM)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 1
        _assert_valid_plan(plan, min_gap=1)

    def test_uniform_interval_pattern(self):
        """Uniform strategy produces roughly even spacing."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(
            removal_percentage=10.0, seed=42, min_gap=0, strategy=Strategy.UNIFORM
        )
        plan = plan_removal(meta, cfg)

        # Check that gaps are roughly equal (within 2 frames)
        if len(plan.frames_to_remove) >= 2:
            gaps = [
                plan.frames_to_remove[i] - plan.frames_to_remove[i - 1]
                for i in range(1, len(plan.frames_to_remove))
            ]
            avg_gap = sum(gaps) / len(gaps)
            for gap in gaps:
                assert abs(gap - avg_gap) <= 2, (
                    f"Gap {gap} deviates too much from avg {avg_gap:.1f}"
                )


# ── Invalid Input Tests ───────────────────────────────────────────────


class TestInvalidInputs:
    """Tests for validation of invalid metadata and config."""

    def test_zero_total_frames_raises(self):
        # Pydantic gt=0 prevents this, but test via model_construct
        meta = VideoMetadata.model_construct(
            total_frames=0,
            frame_rate=30.0,
            duration_seconds=1.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        cfg = _make_config()
        with pytest.raises(ValidationError):
            plan_removal(meta, cfg)

    def test_negative_removal_percentage_raises(self):
        with pytest.raises(PydanticValidationError):
            PlannerConfig(removal_percentage=-5.0)

    def test_removal_percentage_over_50_raises(self):
        with pytest.raises(PydanticValidationError):
            PlannerConfig(removal_percentage=51.0)

    def test_min_gap_gte_block_size_raises(self):
        meta = _make_metadata()
        cfg = _make_config(block_size=10, min_gap=10)
        with pytest.raises(ValidationError):
            plan_removal(meta, cfg)

    def test_min_gap_greater_than_block_size_raises(self):
        meta = _make_metadata()
        cfg = _make_config(block_size=5, min_gap=10)
        with pytest.raises(ValidationError):
            plan_removal(meta, cfg)

    def test_negative_seed_raises(self):
        with pytest.raises(PydanticValidationError):
            PlannerConfig(removal_percentage=10.0, seed=-1)


# ── Infeasible Request Tests ──────────────────────────────────────────


class TestInfeasibleRequests:
    """Tests for infeasible constraint detection."""

    def test_removal_count_exceeds_max_raises(self):
        """High removal % with large min_gap is infeasible."""
        meta = _make_metadata(total_frames=20)
        cfg = _make_config(removal_percentage=50.0, min_gap=10)
        with pytest.raises(PlanningError):
            plan_removal(meta, cfg)

    def test_video_too_short_for_gap_raises(self):
        """Video shorter than min_gap+1 is infeasible."""
        meta = _make_metadata(total_frames=5)
        cfg = _make_config(removal_percentage=10.0, min_gap=10)
        with pytest.raises(PlanningError):
            plan_removal(meta, cfg)

    def test_tight_constraints_raise_planning_error(self):
        """Very tight constraints should raise PlanningError."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=50.0, min_gap=5)
        with pytest.raises(PlanningError):
            plan_removal(meta, cfg)


# ── Deterministic Output Tests ────────────────────────────────────────


class TestDeterministicOutput:
    """Tests for deterministic plan generation."""

    def test_same_seed_same_plan(self):
        """Same inputs + same seed → identical plan."""
        meta = _make_metadata(total_frames=200)
        cfg = _make_config(removal_percentage=12.0, seed=42)

        plan_a = plan_removal(meta, cfg)
        plan_b = plan_removal(meta, cfg)

        assert plan_a.frames_to_remove == plan_b.frames_to_remove
        assert plan_a.removal_count == plan_b.removal_count
        assert plan_a.actual_percentage == plan_b.actual_percentage

    def test_same_seed_distributed(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(
            removal_percentage=10.0, seed=99, strategy=Strategy.DISTRIBUTED
        )

        plan_a = plan_removal(meta, cfg)
        plan_b = plan_removal(meta, cfg)
        assert plan_a.frames_to_remove == plan_b.frames_to_remove

    def test_same_seed_random(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=99, strategy=Strategy.RANDOM)

        plan_a = plan_removal(meta, cfg)
        plan_b = plan_removal(meta, cfg)
        assert plan_a.frames_to_remove == plan_b.frames_to_remove

    def test_same_seed_uniform(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=99, strategy=Strategy.UNIFORM)

        plan_a = plan_removal(meta, cfg)
        plan_b = plan_removal(meta, cfg)
        assert plan_a.frames_to_remove == plan_b.frames_to_remove

    def test_no_seed_generates_valid_plan(self):
        """When seed=None, plan is still valid (seed is generated)."""
        meta = _make_metadata(total_frames=100)
        cfg = PlannerConfig(removal_percentage=10.0, seed=None)

        plan = plan_removal(meta, cfg)
        assert plan.seed_used >= 0
        _assert_valid_plan(plan, min_gap=1)

    def test_plan_seed_matches_config(self):
        """seed_used in plan matches the config seed."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=777)

        plan = plan_removal(meta, cfg)
        assert plan.seed_used == 777


# ── Edge Case Tests ───────────────────────────────────────────────────


class TestEdgeCases:
    """Tests for documented edge cases (Specification Section 19)."""

    def test_single_frame_video(self):
        """Section 19.1: Single frame video."""
        meta = _make_metadata(total_frames=1)
        cfg = _make_config(removal_percentage=50.0, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 1
        assert 0 in plan.frames_to_remove

    def test_two_frame_video_zero_gap(self):
        """Section 19.2: Two frames, min_gap=0."""
        meta = _make_metadata(total_frames=2)
        cfg = _make_config(removal_percentage=50.0, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 1
        _assert_valid_plan(plan, min_gap=0)

    def test_two_frame_video_gap_one(self):
        """Section 19.2: Two frames, min_gap=1 — can only remove 1."""
        meta = _make_metadata(total_frames=2)
        cfg = _make_config(removal_percentage=50.0, min_gap=1)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 1
        _assert_valid_plan(plan, min_gap=1)

    def test_very_short_video(self):
        """Section 19.3: Very short video (< block_size)."""
        meta = _make_metadata(total_frames=10)
        cfg = _make_config(removal_percentage=20.0, min_gap=0, block_size=30)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 2
        _assert_valid_plan(plan, min_gap=0)

    def test_very_long_video(self):
        """Section 19.4: Very long video (1M+ frames)."""
        meta = _make_metadata(total_frames=100_000)
        cfg = _make_config(removal_percentage=1.0, seed=42, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 1000
        _assert_valid_plan(plan, min_gap=0)

    def test_high_removal_percentage(self):
        """Section 19.5: 50% removal."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=50.0, seed=42, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 50
        _assert_valid_plan(plan, min_gap=0)

    def test_zero_min_gap(self):
        """Section 19.6: Zero min_gap allows consecutive removals."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=20.0, seed=42, min_gap=0)
        plan = plan_removal(meta, cfg)

        _assert_valid_plan(plan, min_gap=0)

    def test_large_min_gap_infeasible(self):
        """Section 19.7: Large min_gap makes removal infeasible."""
        meta = _make_metadata(total_frames=200)
        # block_size must be > min_gap to pass config validation
        cfg = _make_config(
            removal_percentage=50.0,
            min_gap=100,
            block_size=200,
        )
        with pytest.raises(PlanningError):
            plan_removal(meta, cfg)

    def test_exact_block_division(self):
        """Section 19.8: total_frames divisible by block_size."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42, block_size=10)
        plan = plan_removal(meta, cfg)

        assert len(plan.blocks) == 10
        _assert_valid_plan(plan, min_gap=1)

    def test_uneven_block_division(self):
        """Section 19.9: total_frames not divisible by block_size."""
        meta = _make_metadata(total_frames=105)
        cfg = _make_config(removal_percentage=10.0, seed=42, block_size=10)
        plan = plan_removal(meta, cfg)

        assert len(plan.blocks) == 11
        _assert_valid_plan(plan, min_gap=1)

    def test_single_block_short_video(self):
        """Section 19.10: Single block (video < 2 * block_size)."""
        meta = _make_metadata(total_frames=20)
        cfg = _make_config(removal_percentage=10.0, seed=42, block_size=30)
        plan = plan_removal(meta, cfg)

        assert len(plan.blocks) == 1
        _assert_valid_plan(plan, min_gap=1)

    def test_min_gap_zero_allows_adjacent(self):
        """min_gap=0 allows frame N and frame N+1."""
        meta = _make_metadata(total_frames=10)
        cfg = _make_config(removal_percentage=50.0, seed=42, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 5
        _assert_valid_plan(plan, min_gap=0)


# ── Output Field Tests ────────────────────────────────────────────────


class TestOutputFields:
    """Tests for correct population of all output fields."""

    def test_output_has_all_fields(self):
        """Plan contains all required output fields."""
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42)
        plan = plan_removal(meta, cfg)

        assert hasattr(plan, "frames_to_remove")
        assert hasattr(plan, "total_frames")
        assert hasattr(plan, "removal_count")
        assert hasattr(plan, "actual_percentage")
        assert hasattr(plan, "seed_used")
        assert hasattr(plan, "strategy_used")
        assert hasattr(plan, "blocks")

    def test_total_frames_matches_input(self):
        meta = _make_metadata(total_frames=500)
        cfg = _make_config()
        plan = plan_removal(meta, cfg)

        assert plan.total_frames == 500

    def test_strategy_used_matches_config(self):
        for strategy in Strategy:
            meta = _make_metadata(total_frames=100)
            cfg = _make_config(
                removal_percentage=10.0, seed=42, min_gap=0, strategy=strategy
            )
            plan = plan_removal(meta, cfg)
            assert plan.strategy_used == strategy.value

    def test_actual_percentage_is_nonzero(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42)
        plan = plan_removal(meta, cfg)

        assert plan.actual_percentage > 0.0

    def test_blocks_have_removals_assigned(self):
        meta = _make_metadata(total_frames=100)
        cfg = _make_config(removal_percentage=10.0, seed=42)
        plan = plan_removal(meta, cfg)

        total_assigned = sum(b.removals_assigned for b in plan.blocks)
        assert total_assigned == plan.removal_count


# ── Performance / Stress Tests ────────────────────────────────────────


class TestPerformance:
    """Stress tests for large inputs."""

    def test_large_video_distributed(self):
        """Distributed strategy handles 50k frames."""
        meta = _make_metadata(total_frames=50_000)
        cfg = _make_config(
            removal_percentage=10.0, seed=42, strategy=Strategy.DISTRIBUTED
        )
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 5000
        _assert_valid_plan(plan, min_gap=1)

    def test_large_video_random(self):
        """Random strategy handles 50k frames."""
        meta = _make_metadata(total_frames=50_000)
        cfg = _make_config(removal_percentage=10.0, seed=42, strategy=Strategy.RANDOM)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 5000
        _assert_valid_plan(plan, min_gap=1)

    def test_large_video_uniform(self):
        """Uniform strategy handles 50k frames."""
        meta = _make_metadata(total_frames=50_000)
        cfg = _make_config(removal_percentage=10.0, seed=42, strategy=Strategy.UNIFORM)
        plan = plan_removal(meta, cfg)

        assert plan.removal_count >= 5000
        _assert_valid_plan(plan, min_gap=1)

    def test_small_block_size_many_blocks(self):
        """Small block_size creates many blocks."""
        meta = _make_metadata(total_frames=10_000)
        cfg = _make_config(removal_percentage=5.0, seed=42, block_size=5, min_gap=0)
        plan = plan_removal(meta, cfg)

        assert len(plan.blocks) >= 2000
        _assert_valid_plan(plan, min_gap=0)

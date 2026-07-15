"""Unit tests for the Distribution Strategy Engine.

Tests cover:
- initialize_rng: deterministic PRNG creation
- is_valid_position: min-gap constraint checking
- distribute_in_block: block-level distribution with retry
- distribute_strategy_distributed: distributed strategy
- distribute_strategy_random: random strategy
- distribute_strategy_uniform: uniform strategy
- Edge cases, determinism, error handling
"""

import random

import pytest

from src.frame_planner.block_generator import assign_quotas, create_adaptive_blocks
from src.frame_planner.distribution import (
    distribute_in_block,
    distribute_strategy_distributed,
    distribute_strategy_random,
    distribute_strategy_uniform,
    initialize_rng,
    is_valid_position,
)
from src.frame_planner.errors import PlanningError
from src.frame_planner.models import Block

# ═══════════════════════════════════════════════════════════════════════
#  initialize_rng
# ═══════════════════════════════════════════════════════════════════════


class TestInitializeRng:
    """Tests for initialize_rng function."""

    def test_returns_random_instance(self):
        """Returns a random.Random instance."""
        rng = initialize_rng(42)
        assert isinstance(rng, random.Random)

    def test_deterministic_sequence(self):
        """Same seed produces same sequence."""
        rng1 = initialize_rng(42)
        rng2 = initialize_rng(42)
        seq1 = [rng1.randint(0, 100) for _ in range(10)]
        seq2 = [rng2.randint(0, 100) for _ in range(10)]
        assert seq1 == seq2

    def test_different_seeds_different_sequences(self):
        """Different seeds produce different sequences."""
        rng1 = initialize_rng(42)
        rng2 = initialize_rng(99)
        seq1 = [rng1.randint(0, 100) for _ in range(10)]
        seq2 = [rng2.randint(0, 100) for _ in range(10)]
        assert seq1 != seq2

    def test_seed_zero(self):
        """Seed zero is valid."""
        rng = initialize_rng(0)
        assert isinstance(rng, random.Random)

    def test_large_seed(self):
        """Large seed values work."""
        rng = initialize_rng(2**31 - 1)
        assert isinstance(rng, random.Random)

    def test_negative_seed_raises(self):
        """Negative seed raises ValueError."""
        with pytest.raises(ValueError, match="seed must be non-negative"):
            initialize_rng(-1)


# ═══════════════════════════════════════════════════════════════════════
#  is_valid_position
# ═══════════════════════════════════════════════════════════════════════


class TestIsValidPosition:
    """Tests for is_valid_position function."""

    def test_empty_existing_positions(self):
        """Any position is valid when no existing positions."""
        assert is_valid_position(5, [], 1) is True

    def test_valid_position_min_gap_1(self):
        """Position far enough from existing is valid."""
        assert is_valid_position(10, [5], 1) is True

    def test_invalid_position_min_gap_1(self):
        """Position too close to existing is invalid."""
        assert is_valid_position(6, [5], 1) is False

    def test_invalid_position_same_as_existing(self):
        """Position equal to existing is invalid."""
        assert is_valid_position(5, [5], 0) is False

    def test_valid_position_min_gap_0(self):
        """Adjacent positions valid with min_gap=0."""
        assert is_valid_position(6, [5], 0) is True

    def test_min_gap_boundary(self):
        """Position exactly min_gap away is invalid."""
        assert is_valid_position(7, [5], 2) is False

    def test_min_gap_plus_one(self):
        """Position min_gap+1 away is valid."""
        assert is_valid_position(8, [5], 2) is True

    def test_multiple_existing_positions(self):
        """Invalid if too close to any existing position."""
        # |7-5|=2 <= 3 → invalid (too close to 5)
        assert is_valid_position(7, [5, 15, 20], 3) is False
        # |10-5|=5 > 3, |15-10|=5 > 3 → valid
        assert is_valid_position(10, [5, 15, 20], 5) is False

    def test_valid_among_multiple(self):
        """Valid if far enough from all existing positions."""
        # |10-5|=5, |15-10|=5, |20-10|=10 — all > 3
        assert is_valid_position(10, [5, 15, 20], 3) is True
        assert is_valid_position(8, [3, 15, 20], 3) is True


# ═══════════════════════════════════════════════════════════════════════
#  distribute_in_block
# ═══════════════════════════════════════════════════════════════════════


class TestDistributeInBlock:
    """Tests for distribute_in_block function."""

    def test_zero_quota_returns_empty(self):
        """Zero quota returns empty list."""
        block = Block(
            start_frame=0,
            end_frame=10,
            frame_count=10,
            removals_assigned=0,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 0, 1, rng)
        assert result == []

    def test_basic_distribution(self):
        """Basic distribution within a block."""
        block = Block(
            start_frame=0,
            end_frame=20,
            frame_count=20,
            removals_assigned=2,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 2, 1, rng)
        assert len(result) == 2
        assert all(0 <= f < 20 for f in result)
        assert result == sorted(result)

    def test_quota_equals_block_size(self):
        """Quota equals block size with min_gap=0."""
        block = Block(
            start_frame=0,
            end_frame=5,
            frame_count=5,
            removals_assigned=5,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 5, 0, rng)
        assert len(result) == 5

    def test_min_gap_respected(self):
        """Selected positions respect min_gap."""
        block = Block(
            start_frame=0,
            end_frame=30,
            frame_count=30,
            removals_assigned=3,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 3, 2, rng)
        assert len(result) == 3
        for i in range(len(result) - 1):
            assert result[i + 1] - result[i] > 2

    def test_sorted_output(self):
        """Output is sorted."""
        block = Block(
            start_frame=10,
            end_frame=50,
            frame_count=40,
            removals_assigned=5,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 5, 1, rng)
        assert result == sorted(result)

    def test_within_block_bounds(self):
        """All positions within block bounds."""
        block = Block(
            start_frame=20,
            end_frame=50,
            frame_count=30,
            removals_assigned=3,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 3, 1, rng)
        assert all(20 <= f < 50 for f in result)

    def test_deterministic_with_same_rng(self):
        """Same RNG state produces same output."""
        block = Block(
            start_frame=0,
            end_frame=30,
            frame_count=30,
            removals_assigned=3,
        )
        rng1 = initialize_rng(42)
        rng2 = initialize_rng(42)
        result1 = distribute_in_block(block, 3, 1, rng1)
        result2 = distribute_in_block(block, 3, 1, rng2)
        assert result1 == result2

    def test_quota_exceeds_candidates_raises(self):
        """PlanningError when quota exceeds available candidates."""
        block = Block(
            start_frame=0,
            end_frame=5,
            frame_count=5,
            removals_assigned=10,
        )
        rng = initialize_rng(42)
        with pytest.raises(PlanningError, match="Block cannot satisfy"):
            distribute_in_block(block, 10, 1, rng)

    def test_single_frame_block(self):
        """Single frame block with quota=1."""
        block = Block(
            start_frame=5,
            end_frame=6,
            frame_count=1,
            removals_assigned=1,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 1, 0, rng)
        assert result == [5]

    def test_min_gap_zero_allows_adjacent(self):
        """min_gap=0 allows adjacent removals."""
        block = Block(
            start_frame=0,
            end_frame=5,
            frame_count=5,
            removals_assigned=5,
        )
        rng = initialize_rng(42)
        result = distribute_in_block(block, 5, 0, rng)
        assert len(result) == 5


# ═══════════════════════════════════════════════════════════════════════
#  distribute_strategy_distributed
# ═══════════════════════════════════════════════════════════════════════


class TestDistributedStrategy:
    """Tests for distribute_strategy_distributed."""

    def test_basic_distribution(self):
        """Basic distributed strategy across blocks."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert len(result) == 10
        assert result == sorted(result)

    def test_all_positions_valid(self):
        """All positions are valid frame indices."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert all(0 <= f < 100 for f in result)

    def test_no_duplicates(self):
        """No duplicate frame indices."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert len(result) == len(set(result))

    def test_min_gap_respected(self):
        """Min-gap constraint is respected."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 2, rng)
        for i in range(len(result) - 1):
            assert result[i + 1] - result[i] > 2

    def test_deterministic(self):
        """Same inputs produce same output."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        result1 = distribute_strategy_distributed(blocks, quotas, 1, initialize_rng(42))
        result2 = distribute_strategy_distributed(blocks, quotas, 1, initialize_rng(42))
        assert result1 == result2

    def test_zero_removals(self):
        """Zero removals returns empty list."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 0)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert result == []

    def test_single_block(self):
        """Single block (short video)."""
        blocks = create_adaptive_blocks(20, 30)
        quotas = assign_quotas(blocks, 5)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert len(result) == 5
        assert all(0 <= f < 20 for f in result)

    def test_large_input(self):
        """Large input: 1M frames."""
        blocks = create_adaptive_blocks(1_000_000, 100)
        quotas = assign_quotas(blocks, 100_000)
        rng = initialize_rng(42)
        result = distribute_strategy_distributed(blocks, quotas, 1, rng)
        assert len(result) == 100_000


# ═══════════════════════════════════════════════════════════════════════
#  distribute_strategy_random
# ═══════════════════════════════════════════════════════════════════════


class TestRandomStrategy:
    """Tests for distribute_strategy_random."""

    def test_basic_random(self):
        """Basic random strategy."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_random(blocks, quotas, 1, rng)
        assert len(result) == 10
        assert result == sorted(result)

    def test_all_positions_valid(self):
        """All positions are valid frame indices."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_random(blocks, quotas, 1, rng)
        assert all(0 <= f < 100 for f in result)

    def test_no_duplicates(self):
        """No duplicate frame indices."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_random(blocks, quotas, 1, rng)
        assert len(result) == len(set(result))

    def test_min_gap_respected(self):
        """Min-gap constraint is respected."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        rng = initialize_rng(42)
        result = distribute_strategy_random(blocks, quotas, 2, rng)
        for i in range(len(result) - 1):
            assert result[i + 1] - result[i] > 2

    def test_deterministic(self):
        """Same seed produces same output."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        result1 = distribute_strategy_random(blocks, quotas, 1, initialize_rng(42))
        result2 = distribute_strategy_random(blocks, quotas, 1, initialize_rng(42))
        assert result1 == result2

    def test_different_seeds_different_output(self):
        """Different seeds may produce different output."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        result1 = distribute_strategy_random(blocks, quotas, 1, initialize_rng(42))
        result2 = distribute_strategy_random(blocks, quotas, 1, initialize_rng(99))
        # Not guaranteed to differ, but generally should for large inputs.
        # Just verify both are valid.
        assert len(result1) == 10
        assert len(result2) == 10

    def test_zero_removals(self):
        """Zero removals returns empty list."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 0)
        rng = initialize_rng(42)
        result = distribute_strategy_random(blocks, quotas, 1, rng)
        assert result == []


# ═══════════════════════════════════════════════════════════════════════
#  distribute_strategy_uniform
# ═══════════════════════════════════════════════════════════════════════


class TestUniformStrategy:
    """Tests for distribute_strategy_uniform."""

    def test_basic_uniform(self):
        """Basic uniform strategy."""
        result = distribute_strategy_uniform(100, 10, 1)
        assert len(result) == 10
        assert result == sorted(result)

    def test_all_positions_valid(self):
        """All positions within frame range."""
        result = distribute_strategy_uniform(100, 10, 1)
        assert all(0 <= f < 100 for f in result)

    def test_no_duplicates(self):
        """No duplicate indices."""
        result = distribute_strategy_uniform(100, 10, 1)
        assert len(result) == len(set(result))

    def test_min_gap_respected(self):
        """Min-gap constraint is respected."""
        result = distribute_strategy_uniform(100, 10, 2)
        for i in range(len(result) - 1):
            assert result[i + 1] - result[i] > 2

    def test_deterministic(self):
        """Same inputs produce same output."""
        result1 = distribute_strategy_uniform(100, 10, 1)
        result2 = distribute_strategy_uniform(100, 10, 1)
        assert result1 == result2

    def test_zero_removals(self):
        """Zero removals returns empty list."""
        result = distribute_strategy_uniform(100, 0, 1)
        assert result == []

    def test_even_interval(self):
        """Removals at approximately equal intervals."""
        result = distribute_strategy_uniform(100, 10, 0)
        intervals = [result[i + 1] - result[i] for i in range(len(result) - 1)]
        # All intervals should be approximately equal (within 1).
        avg = sum(intervals) / len(intervals)
        assert all(abs(iv - avg) <= 1 for iv in intervals)

    def test_single_removal(self):
        """Single removal placed at midpoint."""
        result = distribute_strategy_uniform(100, 1, 0)
        assert len(result) == 1
        # interval = 100, start = 50
        assert result[0] == 50

    def test_high_removal_rate(self):
        """High removal rate (50%)."""
        result = distribute_strategy_uniform(100, 50, 0)
        assert len(result) == 50

    def test_invalid_total_frames(self):
        """Zero total_frames raises ValueError."""
        with pytest.raises(ValueError, match="total_frames must be positive"):
            distribute_strategy_uniform(0, 10, 1)

    def test_negative_total_frames(self):
        """Negative total_frames raises ValueError."""
        with pytest.raises(ValueError, match="total_frames must be positive"):
            distribute_strategy_uniform(-1, 10, 1)

    def test_negative_removal_count(self):
        """Negative removal_count raises ValueError."""
        with pytest.raises(ValueError, match="removal_count must be non-negative"):
            distribute_strategy_uniform(100, -1, 1)

    def test_removal_count_exceeds_frames(self):
        """removal_count > total_frames raises PlanningError."""
        with pytest.raises(PlanningError, match="Uniform strategy cannot"):
            distribute_strategy_uniform(5, 10, 0)

    def test_min_gap_prevents_placement(self):
        """Strict min_gap may prevent full placement."""
        # With min_gap=50, can only fit 1 removal in 100 frames.
        # Requesting 3 should raise PlanningError.
        with pytest.raises(PlanningError, match="Uniform strategy cannot"):
            distribute_strategy_uniform(100, 3, 50)

    def test_interval_calculation(self):
        """Interval = total_frames // removal_count."""
        # 100 frames / 10 removals = interval 10
        result = distribute_strategy_uniform(100, 10, 0)
        assert len(result) == 10
        # First position should be interval // 2 = 5
        assert result[0] == 5

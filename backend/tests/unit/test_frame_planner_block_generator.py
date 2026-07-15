"""Unit tests for the Adaptive Block Generator.

Tests cover:
- Exact division
- Uneven division
- Single-block videos
- Many blocks
- Boundary conditions
- Coverage validation
- No overlap
- No gaps
- Deterministic output
- Large inputs
- Quota assignment
- Edge cases
"""

import math

import pytest

from src.frame_planner.block_generator import assign_quotas, create_adaptive_blocks
from src.frame_planner.models import Block


class TestCreateAdaptiveBlocks:
    """Tests for create_adaptive_blocks function."""

    # ── Exact Division ──────────────────────────────────────────────────

    def test_exact_division_100_by_10(self):
        """Exact division: 100 frames / block_size=10 → 10 blocks of 10."""
        blocks = create_adaptive_blocks(100, 10)
        assert len(blocks) == 10
        for block in blocks:
            assert block.frame_count == 10

    def test_exact_division_60_by_20(self):
        """Exact division: 60 frames / block_size=20 → 3 blocks of 20."""
        blocks = create_adaptive_blocks(60, 20)
        assert len(blocks) == 3
        for block in blocks:
            assert block.frame_count == 20

    def test_exact_division_1000_by_100(self):
        """Exact division: 1000 frames / block_size=100 → 10 blocks of 100."""
        blocks = create_adaptive_blocks(1000, 100)
        assert len(blocks) == 10
        for block in blocks:
            assert block.frame_count == 100

    # ── Uneven Division ─────────────────────────────────────────────────

    def test_uneven_division_105_by_10(self):
        """Uneven division: 105 frames / block_size=10 → 11 blocks."""
        blocks = create_adaptive_blocks(105, 10)
        assert len(blocks) == 11
        # First 5 blocks have 10 frames, last 6 blocks have 9 frames
        # Actually: base_size = 105 // 11 = 9, remainder = 105 % 11 = 6
        # So first 6 blocks have 10 frames, last 5 blocks have 9 frames
        total = sum(b.frame_count for b in blocks)
        assert total == 105

    def test_uneven_division_100_by_30(self):
        """Uneven division: 100 frames / block_size=30 → 4 blocks."""
        blocks = create_adaptive_blocks(100, 30)
        assert len(blocks) == 4
        # base_size = 100 // 4 = 25, remainder = 100 % 4 = 0
        # All blocks have 25 frames
        for block in blocks:
            assert block.frame_count == 25

    def test_uneven_division_7_by_3(self):
        """Uneven division: 7 frames / block_size=3 → 3 blocks."""
        blocks = create_adaptive_blocks(7, 3)
        assert len(blocks) == 3
        # base_size = 7 // 3 = 2, remainder = 7 % 3 = 1
        # First block has 3 frames, last 2 blocks have 2 frames
        total = sum(b.frame_count for b in blocks)
        assert total == 7

    def test_uneven_division_remainder_distribution(self):
        """Remainder frames distributed across first blocks."""
        blocks = create_adaptive_blocks(10, 3)
        assert len(blocks) == 4
        # base_size = 10 // 4 = 2, remainder = 10 % 4 = 2
        # First 2 blocks have 3 frames, last 2 blocks have 2 frames
        assert blocks[0].frame_count == 3
        assert blocks[1].frame_count == 3
        assert blocks[2].frame_count == 2
        assert blocks[3].frame_count == 2

    # ── Single Block ────────────────────────────────────────────────────

    def test_single_block_small_video(self):
        """Single block: 20 frames / block_size=30 → 1 block."""
        blocks = create_adaptive_blocks(20, 30)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 20
        assert blocks[0].start_frame == 0
        assert blocks[0].end_frame == 20

    def test_single_block_exact_half(self):
        """Single block: 10 frames / block_size=10 → 1 block (num_blocks=1)."""
        blocks = create_adaptive_blocks(10, 10)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 10

    def test_single_block_one_frame(self):
        """Single block: 1 frame / block_size=10 → 1 block."""
        blocks = create_adaptive_blocks(1, 10)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 1
        assert blocks[0].start_frame == 0
        assert blocks[0].end_frame == 1

    def test_single_block_two_frames(self):
        """Single block: 2 frames / block_size=10 → 1 block."""
        blocks = create_adaptive_blocks(2, 10)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 2

    # ── Many Blocks ─────────────────────────────────────────────────────

    def test_many_blocks_1000_by_1(self):
        """Many blocks: 1000 frames / block_size=1 → 1000 blocks."""
        blocks = create_adaptive_blocks(1000, 1)
        assert len(blocks) == 1000
        for i, block in enumerate(blocks):
            assert block.frame_count == 1
            assert block.start_frame == i
            assert block.end_frame == i + 1

    def test_many_blocks_100_by_5(self):
        """Many blocks: 100 frames / block_size=5 → 20 blocks."""
        blocks = create_adaptive_blocks(100, 5)
        assert len(blocks) == 20
        for block in blocks:
            assert block.frame_count == 5

    # ── Boundary Conditions ─────────────────────────────────────────────

    def test_block_size_one(self):
        """Block size 1: each frame is its own block."""
        blocks = create_adaptive_blocks(5, 1)
        assert len(blocks) == 5
        for i, block in enumerate(blocks):
            assert block.start_frame == i
            assert block.end_frame == i + 1
            assert block.frame_count == 1

    def test_block_size_equals_total_frames(self):
        """Block size equals total frames: single block."""
        blocks = create_adaptive_blocks(50, 50)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 50

    def test_block_size_one_more_than_total(self):
        """Block size > total frames: single block."""
        blocks = create_adaptive_blocks(50, 51)
        assert len(blocks) == 1
        assert blocks[0].frame_count == 50

    # ── Coverage Validation ─────────────────────────────────────────────

    def test_coverage_no_gaps(self):
        """All frames covered with no gaps."""
        for total in [10, 50, 100, 105, 1000]:
            for bs in [1, 3, 7, 10, 30, 50]:
                blocks = create_adaptive_blocks(total, bs)
                # Verify contiguous coverage
                for i in range(len(blocks) - 1):
                    assert blocks[i].end_frame == blocks[i + 1].start_frame
                # Verify first block starts at 0
                assert blocks[0].start_frame == 0
                # Verify last block ends at total_frames
                assert blocks[-1].end_frame == total

    def test_coverage_total_frames(self):
        """Sum of frame_count equals total_frames."""
        for total in [1, 2, 10, 50, 100, 105, 1000, 10000]:
            for bs in [1, 3, 7, 10, 30, 50]:
                blocks = create_adaptive_blocks(total, bs)
                total_count = sum(b.frame_count for b in blocks)
                assert total_count == total, (
                    f"total_frames={total}, block_size={bs}: "
                    f"sum={total_count}, expected={total}"
                )

    # ── No Overlap ──────────────────────────────────────────────────────

    def test_no_overlap(self):
        """No blocks overlap."""
        for total in [10, 50, 100, 105]:
            for bs in [1, 3, 7, 10, 30]:
                blocks = create_adaptive_blocks(total, bs)
                for i in range(len(blocks) - 1):
                    assert blocks[i].end_frame <= blocks[i + 1].start_frame

    # ── Ordering ────────────────────────────────────────────────────────

    def test_blocks_ordered_by_start_frame(self):
        """Blocks are ordered by start_frame."""
        blocks = create_adaptive_blocks(100, 30)
        for i in range(len(blocks) - 1):
            assert blocks[i].start_frame < blocks[i + 1].start_frame

    def test_blocks_start_frames_ascending(self):
        """Start frames are strictly ascending."""
        blocks = create_adaptive_blocks(105, 10)
        starts = [b.start_frame for b in blocks]
        assert starts == sorted(starts)
        assert len(starts) == len(set(starts))

    # ── Deterministic Output ────────────────────────────────────────────

    def test_deterministic_output(self):
        """Same input produces identical output."""
        for _ in range(10):
            blocks1 = create_adaptive_blocks(100, 30)
            blocks2 = create_adaptive_blocks(100, 30)
            assert len(blocks1) == len(blocks2)
            for b1, b2 in zip(blocks1, blocks2, strict=False):
                assert b1.start_frame == b2.start_frame
                assert b1.end_frame == b2.end_frame
                assert b1.frame_count == b2.frame_count

    def test_deterministic_uneven(self):
        """Deterministic for uneven division."""
        for _ in range(10):
            blocks1 = create_adaptive_blocks(105, 10)
            blocks2 = create_adaptive_blocks(105, 10)
            assert len(blocks1) == len(blocks2)
            for b1, b2 in zip(blocks1, blocks2, strict=False):
                assert b1.start_frame == b2.start_frame
                assert b1.end_frame == b2.end_frame

    # ── Large Inputs ────────────────────────────────────────────────────

    def test_large_input_1000000(self):
        """Large input: 1,000,000 frames."""
        blocks = create_adaptive_blocks(1_000_000, 30)
        assert len(blocks) == math.ceil(1_000_000 / 30)
        total = sum(b.frame_count for b in blocks)
        assert total == 1_000_000

    def test_large_input_10000000(self):
        """Very large input: 10,000,000 frames."""
        blocks = create_adaptive_blocks(10_000_000, 100)
        assert len(blocks) == math.ceil(10_000_000 / 100)
        total = sum(b.frame_count for b in blocks)
        assert total == 10_000_000

    # ── Block Model Fields ──────────────────────────────────────────────

    def test_block_removals_assigned_zero(self):
        """All blocks have removals_assigned=0 by default."""
        blocks = create_adaptive_blocks(100, 30)
        for block in blocks:
            assert block.removals_assigned == 0

    def test_block_fields_consistent(self):
        """frame_count equals end_frame - start_frame."""
        blocks = create_adaptive_blocks(105, 10)
        for block in blocks:
            assert block.frame_count == block.end_frame - block.start_frame

    # ── Error Cases ─────────────────────────────────────────────────────

    def test_zero_total_frames_raises(self):
        """Zero total_frames raises ValueError."""
        with pytest.raises(ValueError, match="total_frames must be positive"):
            create_adaptive_blocks(0, 10)

    def test_negative_total_frames_raises(self):
        """Negative total_frames raises ValueError."""
        with pytest.raises(ValueError, match="total_frames must be positive"):
            create_adaptive_blocks(-1, 10)

    def test_zero_block_size_raises(self):
        """Zero block_size raises ValueError."""
        with pytest.raises(ValueError, match="block_size must be positive"):
            create_adaptive_blocks(100, 0)

    def test_negative_block_size_raises(self):
        """Negative block_size raises ValueError."""
        with pytest.raises(ValueError, match="block_size must be positive"):
            create_adaptive_blocks(100, -1)


class TestAssignQuotas:
    """Tests for assign_quotas function."""

    # ── Basic Quota Assignment ──────────────────────────────────────────

    def test_basic_quota_assignment(self):
        """Basic proportional quota assignment."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        assert sum(quotas) == 10
        assert len(quotas) == len(blocks)

    def test_quota_sum_matches_total(self):
        """Sum of quotas always equals total_removals."""
        for total in [10, 50, 100]:
            for bs in [1, 3, 10, 30]:
                blocks = create_adaptive_blocks(total, bs)
                for removals in [0, 1, 5, 10, 25, 50]:
                    if removals <= total:
                        quotas = assign_quotas(blocks, removals)
                        assert sum(quotas) == removals, (
                            f"total={total}, bs={bs}, removals={removals}: "
                            f"sum={sum(quotas)}"
                        )

    def test_quota_proportional_to_block_size(self):
        """Larger blocks get proportionally more removals."""
        blocks = [
            Block(start_frame=0, end_frame=50, frame_count=50, removals_assigned=0),
            Block(start_frame=50, end_frame=100, frame_count=50, removals_assigned=0),
        ]
        quotas = assign_quotas(blocks, 10)
        # Equal blocks should get equal quotas
        assert quotas[0] == quotas[1]

    def test_quota_unequal_blocks(self):
        """Unequal blocks get proportional quotas."""
        blocks = [
            Block(start_frame=0, end_frame=75, frame_count=75, removals_assigned=0),
            Block(start_frame=75, end_frame=100, frame_count=25, removals_assigned=0),
        ]
        quotas = assign_quotas(blocks, 10)
        assert sum(quotas) == 10
        # Larger block should get more removals
        assert quotas[0] >= quotas[1]

    # ── Zero Removals ───────────────────────────────────────────────────

    def test_zero_removals(self):
        """Zero removals gives all zero quotas."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 0)
        assert all(q == 0 for q in quotas)
        assert sum(quotas) == 0

    # ── Single Block ────────────────────────────────────────────────────

    def test_single_block_quota(self):
        """Single block gets all removals."""
        blocks = create_adaptive_blocks(20, 30)
        quotas = assign_quotas(blocks, 10)
        assert len(quotas) == 1
        assert quotas[0] == 10

    def test_single_block_all_frames(self):
        """Single block with all removals."""
        blocks = create_adaptive_blocks(50, 50)
        quotas = assign_quotas(blocks, 50)
        assert quotas[0] == 50

    # ── Exact Division ──────────────────────────────────────────────────

    def test_exact_division_equal_blocks(self):
        """Exact division with equal blocks."""
        blocks = create_adaptive_blocks(100, 25)
        quotas = assign_quotas(blocks, 20)
        assert sum(quotas) == 20
        # All blocks same size, so quotas should be equal
        assert all(q == 5 for q in quotas)

    # ── Rounding Adjustment ─────────────────────────────────────────────

    def test_rounding_adjustment_positive(self):
        """Positive rounding adjustment distributes to first blocks."""
        blocks = [
            Block(start_frame=0, end_frame=3, frame_count=3, removals_assigned=0),
            Block(start_frame=3, end_frame=6, frame_count=3, removals_assigned=0),
            Block(start_frame=6, end_frame=10, frame_count=4, removals_assigned=0),
        ]
        quotas = assign_quotas(blocks, 7)
        assert sum(quotas) == 7

    def test_rounding_adjustment_negative(self):
        """Negative rounding adjustment subtracts from first blocks."""
        blocks = [
            Block(start_frame=0, end_frame=3, frame_count=3, removals_assigned=0),
            Block(start_frame=3, end_frame=6, frame_count=3, removals_assigned=0),
            Block(start_frame=6, end_frame=10, frame_count=4, removals_assigned=0),
        ]
        quotas = assign_quotas(blocks, 2)
        assert sum(quotas) == 2

    # ── No Negative Quotas ──────────────────────────────────────────────

    def test_no_negative_quotas(self):
        """No block has a negative quota."""
        blocks = create_adaptive_blocks(100, 30)
        quotas = assign_quotas(blocks, 10)
        assert all(q >= 0 for q in quotas)

    def test_no_negative_quotas_edge_case(self):
        """No negative quotas even with many blocks and few removals."""
        blocks = [
            Block(start_frame=i, end_frame=i + 1, frame_count=1, removals_assigned=0)
            for i in range(100)
        ]
        quotas = assign_quotas(blocks, 5)
        assert all(q >= 0 for q in quotas)
        assert sum(quotas) == 5

    # ── Deterministic Output ────────────────────────────────────────────

    def test_deterministic_quotas(self):
        """Same input produces identical quotas."""
        blocks = create_adaptive_blocks(100, 30)
        for _ in range(10):
            quotas1 = assign_quotas(blocks, 10)
            quotas2 = assign_quotas(blocks, 10)
            assert quotas1 == quotas2

    # ── Large Inputs ────────────────────────────────────────────────────

    def test_large_input_quotas(self):
        """Large input with many blocks."""
        blocks = create_adaptive_blocks(1_000_000, 30)
        quotas = assign_quotas(blocks, 100_000)
        assert sum(quotas) == 100_000
        assert len(quotas) == len(blocks)

    # ── Error Cases ─────────────────────────────────────────────────────

    def test_empty_blocks_raises(self):
        """Empty blocks list raises ValueError."""
        with pytest.raises(ValueError, match="blocks list must not be empty"):
            assign_quotas([], 10)

    def test_negative_removals_raises(self):
        """Negative total_removals raises ValueError."""
        blocks = create_adaptive_blocks(100, 30)
        with pytest.raises(ValueError, match="total_removals must be non-negative"):
            assign_quotas(blocks, -1)

    # ── Integration with create_adaptive_blocks ─────────────────────────

    def test_integration_exact_division(self):
        """Integration: exact division with quota assignment."""
        blocks = create_adaptive_blocks(100, 10)
        quotas = assign_quotas(blocks, 10)
        assert sum(quotas) == 10
        assert len(quotas) == 10
        assert all(q == 1 for q in quotas)

    def test_integration_uneven_division(self):
        """Integration: uneven division with quota assignment."""
        blocks = create_adaptive_blocks(105, 10)
        quotas = assign_quotas(blocks, 10)
        assert sum(quotas) == 10
        assert len(quotas) == len(blocks)

    def test_integration_single_block(self):
        """Integration: single block with quota assignment."""
        blocks = create_adaptive_blocks(20, 30)
        quotas = assign_quotas(blocks, 10)
        assert sum(quotas) == 10
        assert len(quotas) == 1

    def test_integration_large_removals(self):
        """Integration: large number of removals."""
        blocks = create_adaptive_blocks(1000, 30)
        quotas = assign_quotas(blocks, 500)
        assert sum(quotas) == 500

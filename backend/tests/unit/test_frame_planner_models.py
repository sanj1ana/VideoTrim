"""Unit tests for Frame Planner core data models."""

import pytest
from pydantic import ValidationError

from src.frame_planner.models import (
    Block,
    FrameRemovalPlan,
    PlannerConfig,
    Strategy,
    VideoMetadata,
)

# ---------------------------------------------------------------------------
# VideoMetadata
# ---------------------------------------------------------------------------


class TestVideoMetadata:
    """Tests for the VideoMetadata model."""

    def test_create_with_valid_data(self):
        meta = VideoMetadata(
            total_frames=300,
            frame_rate=30.0,
            duration_seconds=10.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        assert meta.total_frames == 300
        assert meta.frame_rate == 30.0
        assert meta.duration_seconds == 10.0
        assert meta.width == 1920
        assert meta.height == 1080
        assert meta.codec == "h264"
        assert meta.format == "mp4"

    def test_rejects_zero_total_frames(self):
        with pytest.raises(ValidationError, match="total_frames"):
            VideoMetadata(
                total_frames=0,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_negative_total_frames(self):
        with pytest.raises(ValidationError, match="total_frames"):
            VideoMetadata(
                total_frames=-1,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_zero_frame_rate(self):
        with pytest.raises(ValidationError, match="frame_rate"):
            VideoMetadata(
                total_frames=300,
                frame_rate=0.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_negative_frame_rate(self):
        with pytest.raises(ValidationError, match="frame_rate"):
            VideoMetadata(
                total_frames=300,
                frame_rate=-24.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_zero_duration(self):
        with pytest.raises(ValidationError, match="duration_seconds"):
            VideoMetadata(
                total_frames=300,
                frame_rate=30.0,
                duration_seconds=0.0,
                width=1920,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_zero_width(self):
        with pytest.raises(ValidationError, match="width"):
            VideoMetadata(
                total_frames=300,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=0,
                height=1080,
                codec="h264",
                format="mp4",
            )

    def test_rejects_zero_height(self):
        with pytest.raises(ValidationError, match="height"):
            VideoMetadata(
                total_frames=300,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=1920,
                height=0,
                codec="h264",
                format="mp4",
            )

    def test_rejects_empty_codec(self):
        with pytest.raises(ValidationError, match="codec"):
            VideoMetadata(
                total_frames=300,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="",
                format="mp4",
            )

    def test_rejects_empty_format(self):
        with pytest.raises(ValidationError, match="format"):
            VideoMetadata(
                total_frames=300,
                frame_rate=30.0,
                duration_seconds=10.0,
                width=1920,
                height=1080,
                codec="h264",
                format="",
            )

    def test_rejects_missing_fields(self):
        with pytest.raises(ValidationError):
            VideoMetadata()


# ---------------------------------------------------------------------------
# PlannerConfig
# ---------------------------------------------------------------------------


class TestPlannerConfig:
    """Tests for the PlannerConfig model."""

    def test_create_with_all_defaults(self):
        cfg = PlannerConfig(removal_percentage=10.0)
        assert cfg.removal_percentage == 10.0
        assert cfg.seed is None
        assert cfg.block_size == 30
        assert cfg.min_gap == 1
        assert cfg.strategy == Strategy.DISTRIBUTED

    def test_create_with_explicit_values(self):
        cfg = PlannerConfig(
            removal_percentage=25.0,
            seed=42,
            block_size=50,
            min_gap=5,
            strategy=Strategy.RANDOM,
        )
        assert cfg.removal_percentage == 25.0
        assert cfg.seed == 42
        assert cfg.block_size == 50
        assert cfg.min_gap == 5
        assert cfg.strategy == Strategy.RANDOM

    def test_rejects_zero_removal_percentage(self):
        with pytest.raises(ValidationError, match="removal_percentage"):
            PlannerConfig(removal_percentage=0.0)

    def test_rejects_negative_removal_percentage(self):
        with pytest.raises(ValidationError, match="removal_percentage"):
            PlannerConfig(removal_percentage=-1.0)

    def test_rejects_removal_percentage_above_50(self):
        with pytest.raises(ValidationError, match="removal_percentage"):
            PlannerConfig(removal_percentage=50.1)

    def test_accepts_removal_percentage_at_50(self):
        cfg = PlannerConfig(removal_percentage=50.0)
        assert cfg.removal_percentage == 50.0

    def test_rejects_negative_seed(self):
        with pytest.raises(ValidationError, match="seed"):
            PlannerConfig(removal_percentage=10.0, seed=-1)

    def test_accepts_seed_zero(self):
        cfg = PlannerConfig(removal_percentage=10.0, seed=0)
        assert cfg.seed == 0

    def test_accepts_none_seed(self):
        cfg = PlannerConfig(removal_percentage=10.0, seed=None)
        assert cfg.seed is None

    def test_rejects_zero_block_size(self):
        with pytest.raises(ValidationError, match="block_size"):
            PlannerConfig(removal_percentage=10.0, block_size=0)

    def test_accepts_block_size_one(self):
        cfg = PlannerConfig(removal_percentage=10.0, block_size=1)
        assert cfg.block_size == 1

    def test_rejects_negative_min_gap(self):
        with pytest.raises(ValidationError, match="min_gap"):
            PlannerConfig(removal_percentage=10.0, min_gap=-1)

    def test_accepts_min_gap_zero(self):
        cfg = PlannerConfig(removal_percentage=10.0, min_gap=0)
        assert cfg.min_gap == 0

    def test_rejects_missing_removal_percentage(self):
        with pytest.raises(ValidationError):
            PlannerConfig()


# ---------------------------------------------------------------------------
# Strategy
# ---------------------------------------------------------------------------


class TestStrategy:
    """Tests for the Strategy enum."""

    def test_distributed_value(self):
        assert Strategy.DISTRIBUTED.value == "distributed"

    def test_random_value(self):
        assert Strategy.RANDOM.value == "random"

    def test_uniform_value(self):
        assert Strategy.UNIFORM.value == "uniform"

    def test_all_strategies_exist(self):
        assert len(Strategy) == 3

    def test_strategy_from_string(self):
        assert Strategy("distributed") == Strategy.DISTRIBUTED
        assert Strategy("random") == Strategy.RANDOM
        assert Strategy("uniform") == Strategy.UNIFORM


# ---------------------------------------------------------------------------
# Block
# ---------------------------------------------------------------------------


class TestBlock:
    """Tests for the Block model."""

    def test_create_with_valid_data(self):
        block = Block(
            start_frame=0,
            end_frame=30,
            frame_count=30,
            removals_assigned=3,
        )
        assert block.start_frame == 0
        assert block.end_frame == 30
        assert block.frame_count == 30
        assert block.removals_assigned == 3

    def test_rejects_negative_start_frame(self):
        with pytest.raises(ValidationError, match="start_frame"):
            Block(
                start_frame=-1,
                end_frame=30,
                frame_count=30,
                removals_assigned=3,
            )

    def test_rejects_zero_end_frame(self):
        with pytest.raises(ValidationError, match="end_frame"):
            Block(
                start_frame=0,
                end_frame=0,
                frame_count=0,
                removals_assigned=0,
            )

    def test_rejects_negative_frame_count(self):
        with pytest.raises(ValidationError, match="frame_count"):
            Block(
                start_frame=0,
                end_frame=30,
                frame_count=-1,
                removals_assigned=0,
            )

    def test_rejects_negative_removals_assigned(self):
        with pytest.raises(ValidationError, match="removals_assigned"):
            Block(
                start_frame=0,
                end_frame=30,
                frame_count=30,
                removals_assigned=-1,
            )

    def test_accepts_zero_frame_count(self):
        block = Block(
            start_frame=0,
            end_frame=1,
            frame_count=0,
            removals_assigned=0,
        )
        assert block.frame_count == 0


# ---------------------------------------------------------------------------
# FrameRemovalPlan
# ---------------------------------------------------------------------------


class TestFrameRemovalPlan:
    """Tests for the FrameRemovalPlan model."""

    def _make_plan(self, **overrides):
        defaults = {
            "frames_to_remove": [5, 15, 25],
            "total_frames": 100,
            "removal_count": 3,
            "actual_percentage": 3.0,
            "seed_used": 42,
            "strategy_used": "distributed",
            "blocks": [],
        }
        defaults.update(overrides)
        return FrameRemovalPlan(**defaults)

    def test_create_with_valid_data(self):
        plan = self._make_plan()
        assert plan.frames_to_remove == [5, 15, 25]
        assert plan.total_frames == 100
        assert plan.removal_count == 3
        assert plan.actual_percentage == 3.0
        assert plan.seed_used == 42
        assert plan.strategy_used == "distributed"
        assert plan.blocks == []

    def test_create_with_blocks(self):
        block = Block(
            start_frame=0,
            end_frame=50,
            frame_count=50,
            removals_assigned=2,
        )
        plan = self._make_plan(blocks=[block])
        assert len(plan.blocks) == 1
        assert plan.blocks[0].start_frame == 0

    def test_rejects_zero_total_frames(self):
        with pytest.raises(ValidationError, match="total_frames"):
            self._make_plan(total_frames=0)

    def test_rejects_negative_removal_count(self):
        with pytest.raises(ValidationError, match="removal_count"):
            self._make_plan(removal_count=-1)

    def test_rejects_negative_actual_percentage(self):
        with pytest.raises(ValidationError, match="actual_percentage"):
            self._make_plan(actual_percentage=-1.0)

    def test_rejects_actual_percentage_above_100(self):
        with pytest.raises(ValidationError, match="actual_percentage"):
            self._make_plan(actual_percentage=100.1)

    def test_accepts_zero_actual_percentage(self):
        plan = self._make_plan(actual_percentage=0.0)
        assert plan.actual_percentage == 0.0

    def test_rejects_negative_seed_used(self):
        with pytest.raises(ValidationError, match="seed_used"):
            self._make_plan(seed_used=-1)

    def test_accepts_empty_frames_to_remove(self):
        plan = self._make_plan(frames_to_remove=[], removal_count=0)
        assert plan.frames_to_remove == []


# ---------------------------------------------------------------------------
# Serialization
# ---------------------------------------------------------------------------


class TestSerialization:
    """Tests for model serialization/deserialization."""

    def test_video_metadata_roundtrip(self):
        meta = VideoMetadata(
            total_frames=300,
            frame_rate=30.0,
            duration_seconds=10.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        data = meta.model_dump()
        restored = VideoMetadata.model_validate(data)
        assert restored == meta

    def test_planner_config_roundtrip(self):
        cfg = PlannerConfig(
            removal_percentage=15.0,
            seed=42,
            block_size=20,
            min_gap=2,
            strategy=Strategy.RANDOM,
        )
        data = cfg.model_dump()
        restored = PlannerConfig.model_validate(data)
        assert restored == cfg

    def test_frame_removal_plan_roundtrip(self):
        plan = FrameRemovalPlan(
            frames_to_remove=[1, 5, 10],
            total_frames=100,
            removal_count=3,
            actual_percentage=3.0,
            seed_used=99,
            strategy_used="uniform",
        )
        data = plan.model_dump()
        restored = FrameRemovalPlan.model_validate(data)
        assert restored == plan

    def test_strategy_in_serialized_config(self):
        cfg = PlannerConfig(removal_percentage=10.0, strategy=Strategy.UNIFORM)
        data = cfg.model_dump()
        assert data["strategy"] == "uniform"

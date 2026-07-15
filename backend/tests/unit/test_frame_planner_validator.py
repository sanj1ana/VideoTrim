"""Unit tests for Frame Planner validation engine."""

import pytest

from src.frame_planner.errors import PlanningError, ValidationError
from src.frame_planner.models import PlannerConfig, Strategy, VideoMetadata
from src.frame_planner.validator import (
    calculate_max_removals,
    validate_config,
    validate_feasibility,
    validate_metadata,
)

# ---------------------------------------------------------------------------
# calculate_max_removals
# ---------------------------------------------------------------------------


class TestCalculateMaxRemovals:
    """Tests for the max-removals helper."""

    def test_zero_gap_returns_total_frames(self):
        assert calculate_max_removals(100, 0) == 100

    def test_gap_one_halves_frames(self):
        # each removal occupies 2 slots → ceil(100/2) = 50
        assert calculate_max_removals(100, 1) == 50

    def test_gap_two(self):
        # each removal occupies 3 slots → ceil(100/3) = 34
        assert calculate_max_removals(100, 2) == 34

    def test_single_frame_zero_gap(self):
        assert calculate_max_removals(1, 0) == 1

    def test_single_frame_gap_one(self):
        # ceil(1/2) = 1 — the single frame can still be removed
        assert calculate_max_removals(1, 1) == 1

    def test_two_frames_gap_one(self):
        # ceil(2/2) = 1
        assert calculate_max_removals(2, 1) == 1

    def test_large_gap_covers_entire_video(self):
        # min_gap=99 on 100 frames → ceil(100/100) = 1
        assert calculate_max_removals(100, 99) == 1

    def test_gap_equal_to_frames_minus_one(self):
        # min_gap=9 on 10 frames → ceil(10/10) = 1
        assert calculate_max_removals(10, 9) == 1


# ---------------------------------------------------------------------------
# validate_metadata
# ---------------------------------------------------------------------------


class TestValidateMetadata:
    """Tests for metadata validation."""

    def _make_metadata(self, **overrides):
        defaults = {
            "total_frames": 300,
            "frame_rate": 30.0,
            "duration_seconds": 10.0,
            "width": 1920,
            "height": 1080,
            "codec": "h264",
            "format": "mp4",
        }
        defaults.update(overrides)
        return VideoMetadata(**defaults)

    def test_valid_metadata_passes(self):
        validate_metadata(self._make_metadata())  # should not raise

    def test_zero_total_frames_raises(self):
        meta = self._make_metadata(total_frames=1)
        # Use model_construct to bypass Pydantic's gt=0 check
        meta = VideoMetadata.model_construct(
            total_frames=0,
            frame_rate=30.0,
            duration_seconds=10.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        with pytest.raises(ValidationError, match="Video has no frames"):
            validate_metadata(meta)

    def test_negative_total_frames_raises(self):
        meta = VideoMetadata.model_construct(
            total_frames=-5,
            frame_rate=30.0,
            duration_seconds=10.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        with pytest.raises(ValidationError, match="Video has no frames"):
            validate_metadata(meta)

    def test_error_message_includes_context(self):
        meta = VideoMetadata.model_construct(
            total_frames=0,
            frame_rate=30.0,
            duration_seconds=10.0,
            width=1920,
            height=1080,
            codec="h264",
            format="mp4",
        )
        with pytest.raises(ValidationError, match="total_frames=0"):
            validate_metadata(meta)


# ---------------------------------------------------------------------------
# validate_config
# ---------------------------------------------------------------------------


class TestValidateConfig:
    """Tests for configuration validation."""

    def _make_config(self, **overrides):
        defaults = {
            "removal_percentage": 10.0,
            "seed": 42,
            "block_size": 30,
            "min_gap": 1,
            "strategy": Strategy.DISTRIBUTED,
        }
        defaults.update(overrides)
        return PlannerConfig(**defaults)

    def test_valid_config_passes(self):
        validate_config(self._make_config())  # should not raise

    def test_min_gap_equals_block_size_raises(self):
        config = PlannerConfig.model_construct(
            removal_percentage=10.0,
            seed=42,
            block_size=10,
            min_gap=10,
            strategy=Strategy.DISTRIBUTED,
        )
        with pytest.raises(
            ValidationError, match="min_gap must be less than block_size"
        ):
            validate_config(config)

    def test_min_gap_greater_than_block_size_raises(self):
        config = PlannerConfig.model_construct(
            removal_percentage=10.0,
            seed=42,
            block_size=5,
            min_gap=10,
            strategy=Strategy.DISTRIBUTED,
        )
        with pytest.raises(
            ValidationError, match="min_gap must be less than block_size"
        ):
            validate_config(config)

    def test_min_gap_less_than_block_size_passes(self):
        validate_config(self._make_config(block_size=30, min_gap=5))

    def test_min_gap_zero_passes(self):
        validate_config(self._make_config(block_size=1, min_gap=0))

    def test_error_message_includes_values(self):
        config = PlannerConfig.model_construct(
            removal_percentage=10.0,
            seed=42,
            block_size=5,
            min_gap=5,
            strategy=Strategy.DISTRIBUTED,
        )
        with pytest.raises(ValidationError, match="min_gap=5"):
            validate_config(config)


# ---------------------------------------------------------------------------
# validate_feasibility
# ---------------------------------------------------------------------------


class TestValidateFeasibility:
    """Tests for feasibility validation."""

    def test_feasible_request_passes(self):
        validate_feasibility(100, 10, 1)  # should not raise

    def test_exact_max_passes(self):
        # max_removals for 100 frames, gap=1 is 50
        validate_feasibility(100, 50, 1)

    def test_one_over_max_raises(self):
        with pytest.raises(PlanningError, match="Cannot remove requested frames"):
            validate_feasibility(100, 51, 1)

    def test_zero_gap_all_frames_passes(self):
        validate_feasibility(100, 100, 0)

    def test_zero_gap_one_over_raises(self):
        with pytest.raises(PlanningError, match="Cannot remove requested frames"):
            validate_feasibility(100, 101, 0)

    def test_video_too_short_for_gap_raises(self):
        # total_frames < min_gap + 1
        with pytest.raises(PlanningError, match="Video too short"):
            validate_feasibility(5, 1, 10)

    def test_single_frame_zero_gap_passes(self):
        validate_feasibility(1, 1, 0)

    def test_single_frame_gap_one_raises(self):
        # total_frames(1) < min_gap+1(2) → video too short
        with pytest.raises(PlanningError, match="Video too short"):
            validate_feasibility(1, 1, 1)

    def test_two_frames_gap_one_exact_max(self):
        # max_removals(2, 1) = ceil(2/2) = 1
        validate_feasibility(2, 1, 1)

    def test_two_frames_gap_one_over_max_raises(self):
        with pytest.raises(PlanningError, match="Cannot remove requested frames"):
            validate_feasibility(2, 2, 1)

    def test_large_gap_infeasible_raises(self):
        with pytest.raises(PlanningError, match="Cannot remove requested frames"):
            validate_feasibility(100, 10, 99)  # max_possible = 1

    def test_error_message_includes_requested_and_max(self):
        with pytest.raises(PlanningError, match="requested=51"):
            validate_feasibility(100, 51, 1)

    def test_error_message_includes_max_possible(self):
        with pytest.raises(PlanningError, match="max_possible=50"):
            validate_feasibility(100, 51, 1)

    def test_error_message_includes_min_gap(self):
        with pytest.raises(PlanningError, match="min_gap=1"):
            validate_feasibility(100, 51, 1)

    def test_video_too_short_error_includes_values(self):
        with pytest.raises(PlanningError, match="total_frames=5, min_gap=10"):
            validate_feasibility(5, 1, 10)


# ---------------------------------------------------------------------------
# Error class format
# ---------------------------------------------------------------------------


class TestErrorFormat:
    """Tests for error message format compliance."""

    def test_validation_error_prefix(self):
        err = ValidationError("test message")
        assert str(err).startswith("ValueError: ")

    def test_validation_error_contains_message(self):
        err = ValidationError("some detail")
        assert "some detail" in str(err)

    def test_planning_error_prefix(self):
        err = PlanningError("test message")
        assert str(err).startswith("PlanningError: ")

    def test_planning_error_contains_message(self):
        err = PlanningError("some detail")
        assert "some detail" in str(err)

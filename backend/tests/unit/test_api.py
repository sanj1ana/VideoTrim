"""Unit tests for the REST API layer.

Tests cover:
- Health endpoint
- Version endpoint
- Successful process request
- Validation errors (422 from Pydantic)
- Service errors (mapped to HTTP status codes)
- Unexpected exception mapping
"""

from unittest.mock import patch

from fastapi.testclient import TestClient

from src.api.main import app
from src.frame_planner.models import FrameRemovalPlan, VideoMetadata
from src.video_executor.executor import ExecutionResult
from src.video_service.errors import (
    AnalyzerServiceError,
    ExecutorServiceError,
    InvalidRequestError,
    PlannerServiceError,
)
from src.video_service.models import ProcessingResult

client = TestClient(app, raise_server_exceptions=False)


# ── Fixtures ────────────────────────────────────────────────────────────


def _make_metadata() -> VideoMetadata:
    return VideoMetadata(
        total_frames=300,
        frame_rate=30.0,
        duration_seconds=10.0,
        width=1920,
        height=1080,
        codec="h264",
        format="mp4",
    )


def _make_plan() -> FrameRemovalPlan:
    return FrameRemovalPlan(
        frames_to_remove=[0, 100, 200],
        total_frames=300,
        removal_count=3,
        actual_percentage=1.0,
        seed_used=42,
        strategy_used="distributed",
    )


def _make_execution_result() -> ExecutionResult:
    return ExecutionResult(
        output_path="/out.mp4",
        frames_removed=3,
        total_frames=300,
    )


def _make_processing_result() -> ProcessingResult:
    return ProcessingResult(
        input_path="/in.mp4",
        output_path="/out.mp4",
        metadata=_make_metadata(),
        plan=_make_plan(),
        execution_result=_make_execution_result(),
    )


# ── Health Endpoint ─────────────────────────────────────────────────────


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_returns_ok(self):
        """Health endpoint returns status ok."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_health_content_type(self):
        """Health endpoint returns JSON."""
        response = client.get("/health")
        assert response.headers["content-type"] == "application/json"


# ── Version Endpoint ────────────────────────────────────────────────────


class TestVersionEndpoint:
    """Tests for GET /version."""

    def test_version_returns_string(self):
        """Version endpoint returns a version string."""
        response = client.get("/version")
        assert response.status_code == 200
        data = response.json()
        assert "version" in data
        assert isinstance(data["version"], str)

    def test_version_format(self):
        """Version follows semver-like format."""
        response = client.get("/version")
        version = response.json()["version"]
        parts = version.split(".")
        assert len(parts) >= 2


# ── Process Endpoint ────────────────────────────────────────────────────


class TestProcessEndpoint:
    """Tests for POST /process."""

    @patch("src.api.routes.process_video")
    def test_successful_process(self, mock_process):
        """Successful process returns 200 with result."""
        mock_process.return_value = _make_processing_result()

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["input_path"] == "/in.mp4"
        assert data["output_path"] == "/out.mp4"
        assert data["frames_removed"] == 3
        assert data["total_frames"] == 300

    @patch("src.api.routes.process_video")
    def test_process_forwards_all_params(self, mock_process):
        """All request params are forwarded to service."""
        mock_process.return_value = _make_processing_result()

        client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
                "strategy": "random",
                "seed": 42,
                "block_size": 50,
                "min_gap": 5,
            },
        )

        mock_process.assert_called_once_with(
            input_path="/in.mp4",
            output_path="/out.mp4",
            removal_percentage=10.0,
            strategy="random",
            seed=42,
            block_size=50,
            min_gap=5,
        )

    @patch("src.api.routes.process_video")
    def test_process_default_params(self, mock_process):
        """Default params are used when not specified."""
        mock_process.return_value = _make_processing_result()

        client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        mock_process.assert_called_once_with(
            input_path="/in.mp4",
            output_path="/out.mp4",
            removal_percentage=10.0,
            strategy="distributed",
            seed=None,
            block_size=30,
            min_gap=1,
        )

    def test_process_missing_input_path(self):
        """Missing input_path returns 422."""
        response = client.post(
            "/process",
            json={
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )
        assert response.status_code == 422

    def test_process_missing_output_path(self):
        """Missing output_path returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "removal_percentage": 10.0,
            },
        )
        assert response.status_code == 422

    def test_process_missing_percentage(self):
        """Missing removal_percentage returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
            },
        )
        assert response.status_code == 422

    def test_process_empty_input_path(self):
        """Empty input_path returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )
        assert response.status_code == 422

    def test_process_zero_percentage(self):
        """Zero removal_percentage returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 0.0,
            },
        )
        assert response.status_code == 422

    def test_process_over_50_percentage(self):
        """removal_percentage > 50 returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 51.0,
            },
        )
        assert response.status_code == 422

    def test_process_negative_seed(self):
        """Negative seed returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
                "seed": -1,
            },
        )
        assert response.status_code == 422

    def test_process_zero_block_size(self):
        """Zero block_size returns 422."""
        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
                "block_size": 0,
            },
        )
        assert response.status_code == 422


# ── Service Error Mapping ───────────────────────────────────────────────


class TestServiceErrorMapping:
    """Tests for service error → HTTP status mapping."""

    @patch("src.api.routes.process_video")
    def test_invalid_request_returns_400(self, mock_process):
        """InvalidRequestError maps to 400."""
        mock_process.side_effect = InvalidRequestError("bad input")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "invalid_request"

    @patch("src.api.routes.process_video")
    def test_analyzer_error_returns_422(self, mock_process):
        """AnalyzerServiceError maps to 422."""
        mock_process.side_effect = AnalyzerServiceError("file not found")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "analyzer_error"

    @patch("src.api.routes.process_video")
    def test_planner_error_returns_422(self, mock_process):
        """PlannerServiceError maps to 422."""
        mock_process.side_effect = PlannerServiceError("infeasible")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 422
        data = response.json()
        assert data["error"] == "planner_error"

    @patch("src.api.routes.process_video")
    def test_executor_error_returns_500(self, mock_process):
        """ExecutorServiceError maps to 500."""
        mock_process.side_effect = ExecutorServiceError("ffmpeg failed")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "executor_error"

    @patch("src.api.routes.process_video")
    def test_unexpected_error_returns_500(self, mock_process):
        """Unexpected exceptions map to 500."""
        mock_process.side_effect = RuntimeError("something broke")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "internal_error"


# ── Error Response Format ───────────────────────────────────────────────


class TestErrorFormat:
    """Tests for error response body format."""

    @patch("src.api.routes.process_video")
    def test_error_has_detail(self, mock_process):
        """Error responses include detail field."""
        mock_process.side_effect = InvalidRequestError("test detail")

        response = client.post(
            "/process",
            json={
                "input_path": "/in.mp4",
                "output_path": "/out.mp4",
                "removal_percentage": 10.0,
            },
        )

        data = response.json()
        assert "detail" in data
        assert "test detail" in data["detail"]

    def test_validation_error_format(self):
        """Pydantic validation errors return proper format."""
        response = client.post("/process", json={})

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

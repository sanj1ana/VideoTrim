"""
Unit tests for the main API app import.
"""

from src.main import app


def test_app_is_fastapi():
    """Test that app is a FastAPI instance."""
    from fastapi import FastAPI

    assert isinstance(app, FastAPI)


def test_app_has_process_route():
    """Test that app has /process route."""
    routes = [r.path for r in app.routes]
    assert "/process" in routes


def test_app_has_health_route():
    """Test that app has /health route."""
    routes = [r.path for r in app.routes]
    assert "/health" in routes


def test_app_has_version_route():
    """Test that app has /version route."""
    routes = [r.path for r in app.routes]
    assert "/version" in routes

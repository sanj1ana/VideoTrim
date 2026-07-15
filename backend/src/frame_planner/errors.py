"""Domain-specific exceptions for the Frame Planner.

These errors follow the format specified in the Frame Planner specification:
    [Error Type]: [Description] - [Context]
"""

from __future__ import annotations


class PlanningError(Exception):
    """Raised when the planner cannot satisfy constraints.

    This occurs when requested removals are infeasible given the
    video length and min_gap constraints.
    """

    def __init__(self, message: str) -> None:
        super().__init__(f"PlanningError: {message}")


class ValidationError(Exception):
    """Raised when input validation fails.

    This occurs when metadata or configuration fields are invalid
    or when cross-field constraints are violated.
    """

    def __init__(self, message: str) -> None:
        super().__init__(f"ValueError: {message}")

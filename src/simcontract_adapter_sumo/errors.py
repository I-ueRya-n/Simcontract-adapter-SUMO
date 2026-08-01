"""Error types for the SUMO adapter package."""
from __future__ import annotations


class SumoAdapterError(Exception):
    """Base error for adapter package failures."""


class ExecutionDependencyError(SumoAdapterError):
    """Raised when a required external executable is unavailable."""


class ExecutionFailedError(SumoAdapterError):
    """Raised when a supervised SUMO execution fails."""

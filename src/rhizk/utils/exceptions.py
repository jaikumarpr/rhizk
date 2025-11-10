"""Custom exception hierarchy for rhizk package.

This module defines all custom exceptions used throughout the package,
providing clear error messages and context for debugging.
"""

from typing import Any, Optional


class RhizkError(Exception):
    """Base exception for all rhizk-related errors.
    
    All custom exceptions in the rhizk package inherit from this base class,
    allowing users to catch all package-specific errors with a single handler.
    
    Args:
        message: Human-readable error message
        context: Optional dictionary with additional error context
    """
    
    def __init__(self, message: str, context: Optional[dict[str, Any]] = None) -> None:
        self.message = message
        self.context = context or {}
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        """Format the error message with context."""
        if not self.context:
            return self.message
        
        context_str = ", ".join(f"{k}={v}" for k, v in self.context.items())
        return f"{self.message} ({context_str})"


class ValidationError(RhizkError):
    """Raised when input validation fails.
    
    This exception is raised when user-provided data fails validation checks,
    such as invalid activity IDs, negative durations, or invalid probabilities.
    
    Example:
        >>> raise ValidationError("Duration must be positive", {"duration": -5})
    """
    pass


class CircularDependencyError(RhizkError):
    """Raised when a circular dependency is detected in the schedule.
    
    This exception is raised when the schedule graph contains a cycle, which
    would make critical path calculation impossible.
    
    Example:
        >>> raise CircularDependencyError(
        ...     "Circular dependency detected",
        ...     {"cycle": ["A", "B", "C", "A"]}
        ... )
    """
    pass


class SimulationError(RhizkError):
    """Raised when an error occurs during Monte Carlo simulation.
    
    This exception is raised when simulation execution fails, such as
    due to invalid schedule state, sampling errors, or resource constraints.
    
    Example:
        >>> raise SimulationError("Failed to complete simulation", {"iteration": 1000})
    """
    pass


class SerializationError(RhizkError):
    """Raised when serialization or deserialization fails.
    
    This exception is raised when saving or loading objects to/from JSON fails,
    such as due to invalid format or incompatible schema versions.
    
    Example:
        >>> raise SerializationError(
        ...     "Unsupported schema version",
        ...     {"expected": "1.0.0", "found": "0.9.0"}
        ... )
    """
    pass


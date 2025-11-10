"""Protocol definitions for type-safe interfaces.

This module defines Protocol classes that establish contracts for various
components in the system, enabling dependency injection and loose coupling.
"""

from datetime import date, datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class CalendarProtocol(Protocol):
    """Protocol defining the interface for calendar implementations.
    
    Calendar implementations determine how days are counted in the schedule,
    such as calendar days (all days) or working days (excluding weekends/holidays).
    """
    
    def is_working_day(self, day: date) -> bool:

        ...
    
    def add_days(self, start: date, days: float) -> date:

        ...


@runtime_checkable
class ProgressCallback(Protocol):
    """Protocol for progress notification callbacks.
    
    Implementations of this protocol receive progress updates during
    long-running operations like Monte Carlo simulations.
    """
    
    def __call__(self, current: int, total: int, message: str = "") -> None:
        """Report progress of an operation.
        
        Args:
            current: Number of completed iterations
            total: Total number of iterations
            message: Optional status message
        """
        ...


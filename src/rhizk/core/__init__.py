"""Core domain models and protocols for rhizk package.

This package contains the fundamental building blocks of the schedule risk
analysis system, including activities, schedules, and calendar implementations.
"""

from .protocols import CalendarProtocol, ProgressCallback

__all__ = [
    "CalendarProtocol",
    "ProgressCallback",
]


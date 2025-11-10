"""Calendar implementations for schedule date calculations.

This module provides different calendar types for calculating working days,
supporting both calendar days and working days with configurable holidays.
"""

from datetime import date, timedelta
from typing import Optional, Set

from .protocols import CalendarProtocol


class CalendarDays:
    """Calendar where all days are considered working days.
    
    This is the simplest calendar implementation, treating every day
    (including weekends and holidays) as a working day. Useful for
    schedules measured in elapsed time rather than work time.
    
    Example:
        >>> calendar = CalendarDays()
        >>> start = date(2025, 1, 1)
        >>> end = calendar.add_days(start, 10)
        >>> print(end)
        2025-01-11
    """
    
    def is_working_day(self, day: date) -> bool:
        """Check if a given date is a working day.
        
        For CalendarDays, all days are working days.
        
        Args:
            day: Date to check
            
        Returns:
            Always True
        """
        return True
    
    def add_days(self, start: date, days: float) -> date:
        """Add a number of calendar days to a start date.
        
        Args:
            start: Starting date
            days: Number of days to add (can be fractional)
            
        Returns:
            End date after adding the specified number of days
        """
        # Convert fractional days to integer days (rounding)
        whole_days = int(round(days))
        return start + timedelta(days=whole_days)


class WorkingDays:
    """Calendar where only weekdays (Monday-Friday) are working days.
    
    This calendar implementation respects weekends and optionally holidays,
    providing more realistic project duration calculations for typical
    business schedules.
    
    Args:
        holidays: Optional set of holiday dates to exclude
        
    Example:
        >>> from datetime import date
        >>> holidays = {date(2025, 1, 1), date(2025, 12, 25)}
        >>> calendar = WorkingDays(holidays=holidays)
        >>> start = date(2025, 1, 1)  # Wednesday
        >>> end = calendar.add_days(start, 5)  # Should skip weekend
        >>> print(end)
        2025-01-09  # Following Thursday (skipping Sat, Sun, and holiday)
    """
    
    def __init__(self, holidays: Optional[Set[date]] = None) -> None:
        """Initialize working days calendar.
        
        Args:
            holidays: Optional set of holiday dates to treat as non-working days
        """
        self.holidays = holidays or set()
    
    def is_working_day(self, day: date) -> bool:
        """Check if a given date is a working day.
        
        A working day is Monday-Friday and not in the holidays set.
        
        Args:
            day: Date to check
            
        Returns:
            True if the day is a working day, False otherwise
        """
        # Monday = 0, Sunday = 6
        is_weekday = day.weekday() < 5
        is_not_holiday = day not in self.holidays
        return is_weekday and is_not_holiday
    
    def add_days(self, start: date, days: float) -> date:
        """Add a number of working days to a start date.
        
        This method skips weekends and holidays when counting days.
        Fractional days are rounded to the nearest whole day.
        
        Args:
            start: Starting date
            days: Number of working days to add (can be fractional)
            
        Returns:
            End date after adding the specified number of working days
        """
        # Convert fractional days to integer
        whole_days = int(round(days))
        
        if whole_days == 0:
            return start
        
        # Determine direction (forward or backward)
        direction = 1 if whole_days > 0 else -1
        remaining_days = abs(whole_days)
        
        current = start
        while remaining_days > 0:
            current = current + timedelta(days=direction)
            if self.is_working_day(current):
                remaining_days -= 1
        
        return current


def create_calendar(
    calendar_type: str = "calendar_days",
    holidays: Optional[Set[date]] = None,
) -> CalendarProtocol:
    """Factory function to create calendar instances.
    
    Args:
        calendar_type: Type of calendar ("calendar_days" or "working_days")
        holidays: Optional set of holidays (only used for working_days)
        
    Returns:
        Calendar instance
        
    Raises:
        ValueError: If calendar_type is not recognized
        
    Example:
        >>> calendar = create_calendar("working_days", holidays={date(2025, 1, 1)})
        >>> print(calendar.is_working_day(date(2025, 1, 1)))
        False
    """
    if calendar_type == "calendar_days":
        return CalendarDays()
    elif calendar_type == "working_days":
        return WorkingDays(holidays=holidays)
    else:
        raise ValueError(
            f"Unknown calendar type: {calendar_type}. "
            f"Must be 'calendar_days' or 'working_days'"
        )


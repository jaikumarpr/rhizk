"""Tests for core domain models."""

import pytest
from datetime import date

from rhizk.core.activity import Activity
from rhizk.core.calendar import CalendarDays, WorkingDays
from rhizk.core.schedule import Schedule
from rhizk.utils.exceptions import ValidationError, CircularDependencyError


class TestActivity:
    """Test Activity model."""
    
    def test_simple_activity(self):
        """Test creating a simple activity."""
        activity = Activity(
            id="A1",
            name="Test Activity",
            duration=10.0
        )
        assert activity.id == "A1"
        assert activity.name == "Test Activity"
        assert activity.duration == 10.0
        assert not activity.has_three_point_estimate
    
    def test_three_point_activity(self):
        """Test creating activity with three-point estimation."""
        activity = Activity(
            id="A1",
            name="Test",
            duration=10.0,
            optimistic=8.0,
            most_likely=10.0,
            pessimistic=15.0
        )
        assert activity.has_three_point_estimate
        assert activity.optimistic == 8.0
        assert activity.most_likely == 10.0
        assert activity.pessimistic == 15.0
    
    def test_invalid_three_point_order(self):
        """Test that three-point estimates must be ordered correctly."""
        with pytest.raises(ValidationError):
            Activity(
                id="A1",
                name="Test",
                duration=10.0,
                optimistic=15.0,  # Wrong: optimistic > most_likely
                most_likely=10.0,
                pessimistic=20.0
            )
    
    def test_negative_duration(self):
        """Test that negative duration raises error."""
        with pytest.raises(ValidationError):
            Activity(
                id="A1",
                name="Test",
                duration=-5.0
            )


class TestCalendar:
    """Test Calendar implementations."""
    
    def test_calendar_days(self):
        """Test CalendarDays calendar."""
        calendar = CalendarDays()
        
        # All days are working days
        assert calendar.is_working_day(date(2025, 1, 1))  # Wednesday
        assert calendar.is_working_day(date(2025, 1, 4))  # Saturday
        assert calendar.is_working_day(date(2025, 1, 5))  # Sunday
        
        # Add 10 days
        start = date(2025, 1, 1)
        end = calendar.add_days(start, 10)
        assert end == date(2025, 1, 11)
    
    def test_working_days(self):
        """Test WorkingDays calendar."""
        calendar = WorkingDays()
        
        # Weekdays are working days
        assert calendar.is_working_day(date(2025, 1, 1))  # Wednesday
        assert calendar.is_working_day(date(2025, 1, 2))  # Thursday
        assert calendar.is_working_day(date(2025, 1, 3))  # Friday
        
        # Weekends are not working days
        assert not calendar.is_working_day(date(2025, 1, 4))  # Saturday
        assert not calendar.is_working_day(date(2025, 1, 5))  # Sunday
    
    def test_working_days_with_holidays(self):
        """Test WorkingDays with holidays."""
        holidays = {date(2025, 1, 1)}  # New Year's Day
        calendar = WorkingDays(holidays=holidays)
        
        # Holiday is not a working day
        assert not calendar.is_working_day(date(2025, 1, 1))
        
        # Other weekdays are working days
        assert calendar.is_working_day(date(2025, 1, 2))


class TestSchedule:
    """Test Schedule model."""
    
    def test_simple_schedule(self):
        """Test creating a simple schedule."""
        schedule = Schedule(name="Test Project")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        schedule.add_activity(id="A2", name="Task 2", duration=20)
        schedule.add_dependency(predecessor="A1", successor="A2")
        
        schedule.validate()
        
        assert len(schedule.get_all_activities()) == 2
        assert schedule.get_total_duration() == 30.0
    
    def test_critical_path(self):
        """Test critical path calculation."""
        schedule = Schedule(name="Test")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        schedule.add_activity(id="A2", name="Task 2", duration=20)
        schedule.add_activity(id="A3", name="Task 3", duration=5)
        
        schedule.add_dependency("A1", "A2")
        schedule.add_dependency("A1", "A3")
        
        schedule.validate()
        
        critical_path = schedule.get_critical_path()
        assert "A1" in critical_path
        assert "A2" in critical_path
        assert "A3" not in critical_path  # Shorter path
    
    def test_circular_dependency(self):
        """Test that circular dependencies are detected."""
        schedule = Schedule(name="Test")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        schedule.add_activity(id="A2", name="Task 2", duration=20)
        schedule.add_activity(id="A3", name="Task 3", duration=15)
        
        schedule.add_dependency("A1", "A2")
        schedule.add_dependency("A2", "A3")
        schedule.add_dependency("A3", "A1")  # Creates cycle
        
        with pytest.raises(CircularDependencyError):
            schedule.validate()
    
    def test_save_and_load(self, tmp_path):
        """Test saving and loading schedule."""
        schedule = Schedule(name="Test Project")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        schedule.add_activity(id="A2", name="Task 2", duration=20)
        schedule.add_dependency("A1", "A2")
        
        # Save
        file_path = tmp_path / "schedule.json"
        schedule.save(file_path)
        
        # Load
        loaded = Schedule.load(file_path)
        assert loaded.name == "Test Project"
        assert len(loaded.get_all_activities()) == 2
        assert loaded.get_total_duration() == 30.0


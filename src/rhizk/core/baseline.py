"""Baseline model for schedule variance tracking.

This module defines the Baseline dataclass for storing schedule snapshots
and calculating variances between planned and current schedules.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional

from .activity import Activity


@dataclass(frozen=True)
class Baseline:
    """Immutable snapshot of schedule state for variance tracking.
    
    A baseline represents a saved state of the schedule at a specific point
    in time, typically after approval or at project start. It enables tracking
    of schedule changes and variances over time.
    
    Args:
        name: Name of the baseline (e.g., "Approved Baseline", "Baseline 1")
        timestamp: When the baseline was created
        activities: Deep copy of all activities at baseline time
        total_duration: Total project duration at baseline time
        
    Example:
        >>> from datetime import datetime
        >>> baseline = Baseline(
        ...     name="Approved Baseline",
        ...     timestamp=datetime.now(),
        ...     activities={"A1": activity1, "A2": activity2},
        ...     total_duration=45.0
        ... )
        >>> variance = baseline.calculate_variance(current_activity)
    """
    
    name: str
    timestamp: datetime
    activities: Dict[str, Activity]
    total_duration: float
    
    def calculate_variance(self, current_activity: Activity) -> Dict[str, float]:
        """Calculate variance for an activity compared to baseline.
        
        Compares current activity state to baseline state and calculates
        differences in duration, start, and finish dates.
        
        Args:
            current_activity: Current state of the activity
            
        Returns:
            Dictionary with variance metrics:
            - duration_variance: Current - baseline duration
            - start_variance: Current - baseline early start
            - finish_variance: Current - baseline early finish
            Returns empty dict if activity not in baseline
            
        Example:
            >>> variance = baseline.calculate_variance(current_activity)
            >>> print(f"Duration variance: {variance['duration_variance']} days")
            Duration variance: 2.5 days
        """
        baseline_activity = self.activities.get(current_activity.id)
        if not baseline_activity:
            return {}
        
        return {
            'duration_variance': current_activity.duration - baseline_activity.duration,
            'start_variance': current_activity.early_start - baseline_activity.early_start,
            'finish_variance': current_activity.early_finish - baseline_activity.early_finish,
        }
    
    def get_activity(self, activity_id: str) -> Optional[Activity]:
        """Get baseline state of an activity.
        
        Args:
            activity_id: ID of activity to retrieve
            
        Returns:
            Activity from baseline, or None if not found
        """
        return self.activities.get(activity_id)
    
    def to_dict(self) -> dict:
        """Convert baseline to dictionary for serialization.
        
        Returns:
            Dictionary representation of baseline
        """
        return {
            "name": self.name,
            "timestamp": self.timestamp.isoformat(),
            "total_duration": self.total_duration,
            "activities": [
                activity.to_dict()
                for activity in self.activities.values()
            ]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Baseline":
        """Create Baseline from dictionary.
        
        Args:
            data: Dictionary with baseline data
            
        Returns:
            Baseline instance
        """
        # Reconstruct activities dictionary
        activities = {}
        for activity_data in data["activities"]:
            activity = Activity.from_dict(activity_data)
            activities[activity.id] = activity
        
        return cls(
            name=data["name"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            activities=activities,
            total_duration=data["total_duration"]
        )
    
    def __str__(self) -> str:
        """String representation of baseline.
        
        Returns:
            Human-readable string
        """
        return (
            f"Baseline(name='{self.name}', "
            f"timestamp={self.timestamp.strftime('%Y-%m-%d %H:%M')}, "
            f"activities={len(self.activities)}, "
            f"duration={self.total_duration:.1f})"
        )

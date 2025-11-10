"""Activity model for schedule representation.

This module defines the Activity dataclass, which represents a single
task or work package in a project schedule.
"""

from dataclasses import dataclass, field
from typing import Optional

from .constraint import ActivityConstraint, ConstraintType
from .dependency import Dependency, DependencyType
from ..utils.exceptions import ValidationError
from ..utils.validation import validate_non_empty_string, validate_positive


@dataclass(frozen=True)
class Activity:
    """Represents a single activity in a project schedule.
    
    An activity is a task or work package with a defined duration and
    optional dependencies on other activities. Activities can use simple
    duration estimates or three-point estimation for uncertainty modeling.
    
    
    Args:
        id: Unique identifier for the activity
        name: Human-readable name
        duration: Most likely duration (used as baseline)
        optimistic: Optional optimistic duration (three-point estimation)
        most_likely: Optional most likely duration (three-point estimation)
        pessimistic: Optional pessimistic duration (three-point estimation)
        predecessors: List of Dependency objects (v1.1+) or strings (v1.0 compat)
        successors: List of Dependency objects (v1.1+) or strings (v1.0 compat)
        is_milestone: True if activity is a milestone (zero duration)
        milestone_type: Optional milestone classification
        parent_wbs: Parent WBS ID for hierarchical structure
        wbs_code: WBS code for this activity
        is_summary: True if activity is a summary task (duration rolled up from children)
        constraint: Optional date constraint
        
    Example:
        >>> # Simple activity
        >>> activity = Activity(
        ...     id="A1",
        ...     name="Design Phase",
        ...     duration=10
        ... )
        
        >>> # Milestone
        >>> milestone = Activity(
        ...     id="M1",
        ...     name="Design Complete",
        ...     duration=0,
        ...     is_milestone=True
        ... )
        
        >>> # Activity with constraint
        >>> from datetime import date
        >>> constrained = Activity(
        ...     id="A2",
        ...     name="Foundation Work",
        ...     duration=5,
        ...     constraint=ActivityConstraint(ConstraintType.SNET, date(2025, 3, 1))
        ... )
    """
    

    id: str
    name: str
    duration: float
    

    optimistic: Optional[float] = None
    most_likely: Optional[float] = None
    pessimistic: Optional[float] = None
    
    predecessors: list[Dependency] = field(default_factory=list)
    successors: list[Dependency] = field(default_factory=list)
    
    is_milestone: bool = False
    milestone_type: Optional[str] = None
    
    parent_wbs: Optional[str] = None
    wbs_code: Optional[str] = None
    is_summary: bool = False
    
    constraint: Optional[ActivityConstraint] = None
    
    early_start: float = 0.0
    early_finish: float = 0.0
    late_start: float = 0.0
    late_finish: float = 0.0
    
    def __post_init__(self) -> None:
        """Validate activity data after initialization."""

        validate_non_empty_string(self.id, "Activity ID")
        validate_non_empty_string(self.name, "Activity name")
        
        if self.duration < 0:
            raise ValidationError(
                "Activity duration cannot be negative",
                {"id": self.id, "duration": self.duration}
            )
        
        if self.is_milestone and self.duration != 0.0:
            raise ValidationError(
                "Milestone must have duration 0.0",
                {"id": self.id, "duration": self.duration}
            )
        
        if self.is_summary and self.duration > 0:
            object.__setattr__(self, 'duration', 0.0)
        
        if self.has_three_point_estimate:
            if not (self.optimistic is not None and 
                    self.most_likely is not None and 
                    self.pessimistic is not None):
                raise ValidationError(
                    "Three-point estimation requires all three values",
                    {
                        "id": self.id,
                        "optimistic": self.optimistic,
                        "most_likely": self.most_likely,
                        "pessimistic": self.pessimistic,
                    }
                )
            

            if not (self.optimistic <= self.most_likely <= self.pessimistic):
                raise ValidationError(
                    "Three-point estimates must satisfy: optimistic <= most_likely <= pessimistic",
                    {
                        "id": self.id,
                        "optimistic": self.optimistic,
                        "most_likely": self.most_likely,
                        "pessimistic": self.pessimistic,
                    }
                )
    
    @property
    def has_three_point_estimate(self) -> bool:
        """Check if activity has three-point estimation data.
        
        Returns:
            True if any three-point value is provided
        """
        return any([
            self.optimistic is not None,
            self.most_likely is not None,
            self.pessimistic is not None
        ])
    
    @property
    def total_float(self) -> float:
        """Calculate total float (slack) for the activity.
        
        Total float is the amount of time an activity can be delayed
        without delaying the project completion.
        
        Returns:
            Total float in days
        """
        return self.late_start - self.early_start
    
    @property
    def free_float(self) -> float:
        """Calculate free float for the activity.
        
        Free float is the amount of time an activity can be delayed
        without delaying any successor activities.
        
        Note: Requires successor information to be accurate.
        
        Returns:
            Free float in days (approximation)
        """
        
        return self.late_finish - self.early_finish
    
    @property
    def is_critical(self) -> bool:
        """Check if activity is on the critical path.
        
        An activity is critical if it has zero total float.
        
        Returns:
            True if activity is critical
        """
        return abs(self.total_float) < 1e-6
    
    def get_predecessor_ids(self) -> list[str]:
        """Get list of predecessor activity IDs (backward compatible).
        
        This method provides backward compatibility with v1.0 where
        predecessors were stored as strings.
        
        Returns:
            List of predecessor activity IDs
        """
        return [dep.predecessor_id for dep in self.predecessors]
    
    def get_successor_ids(self) -> list[str]:
        """Get list of successor activity IDs (backward compatible).
        
        This method provides backward compatibility with v1.0 where
        successors were stored as strings.
        
        Returns:
            List of successor activity IDs
        """
        return [dep.predecessor_id for dep in self.successors]
    
    def with_cpm_values(
        self,
        early_start: float,
        early_finish: float,
        late_start: float,
        late_finish: float,
    ) -> "Activity":
        """Create a new Activity with updated CPM values.
        
        Since Activity is immutable (frozen=True), this method returns
        a new instance with updated CPM calculation results.
        
        Args:
            early_start: Early start time
            early_finish: Early finish time
            late_start: Late start time
            late_finish: Late finish time
            
        Returns:
            New Activity instance with updated CPM values
        """
        return Activity(
            id=self.id,
            name=self.name,
            duration=self.duration,
            optimistic=self.optimistic,
            most_likely=self.most_likely,
            pessimistic=self.pessimistic,
            predecessors=self.predecessors,
            successors=self.successors,
            is_milestone=self.is_milestone,
            milestone_type=self.milestone_type,
            parent_wbs=self.parent_wbs,
            wbs_code=self.wbs_code,
            is_summary=self.is_summary,
            constraint=self.constraint,
            early_start=early_start,
            early_finish=early_finish,
            late_start=late_start,
            late_finish=late_finish,
        )
    
    def to_dict(self) -> dict:
        """Convert activity to dictionary for serialization.
        
        Returns:
            Dictionary representation
        """
        return {
            "id": self.id,
            "name": self.name,
            "duration": self.duration,
            "optimistic": self.optimistic,
            "most_likely": self.most_likely,
            "pessimistic": self.pessimistic,
            "predecessors": [dep.to_dict() for dep in self.predecessors],
            "successors": [dep.to_dict() for dep in self.successors],
            "is_milestone": self.is_milestone,
            "milestone_type": self.milestone_type,
            "parent_wbs": self.parent_wbs,
            "wbs_code": self.wbs_code,
            "is_summary": self.is_summary,
            "constraint": self.constraint.to_dict() if self.constraint else None,
            "early_start": self.early_start,
            "early_finish": self.early_finish,
            "late_start": self.late_start,
            "late_finish": self.late_finish,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Activity":
        """Create Activity from dictionary with backward compatibility.
        
        Supports both v1.0 format (string predecessors/successors) and
        v1.1 format (Dependency objects).
        
        Args:
            data: Dictionary with activity data
            
        Returns:
            Activity instance
        """
        predecessors_data = data.get("predecessors", [])
        if predecessors_data and isinstance(predecessors_data[0], str):
            predecessors = [
                Dependency(pred_id, DependencyType.FS, 0.0)
                for pred_id in predecessors_data
            ]
        elif predecessors_data and isinstance(predecessors_data[0], dict):
            predecessors = [Dependency.from_dict(d) for d in predecessors_data]
        else:
            predecessors = []
        
        successors_data = data.get("successors", [])
        if successors_data and isinstance(successors_data[0], str):
            successors = [
                Dependency(succ_id, DependencyType.FS, 0.0)
                for succ_id in successors_data
            ]
        elif successors_data and isinstance(successors_data[0], dict):
            successors = [Dependency.from_dict(d) for d in successors_data]
        else:
            successors = []
        
        constraint = None
        if data.get("constraint"):
            constraint = ActivityConstraint.from_dict(data["constraint"])
        
        return cls(
            id=data["id"],
            name=data["name"],
            duration=data["duration"],
            optimistic=data.get("optimistic"),
            most_likely=data.get("most_likely"),
            pessimistic=data.get("pessimistic"),
            predecessors=predecessors,
            successors=successors,
            is_milestone=data.get("is_milestone", False),
            milestone_type=data.get("milestone_type"),
            parent_wbs=data.get("parent_wbs"),
            wbs_code=data.get("wbs_code"),
            is_summary=data.get("is_summary", False),
            constraint=constraint,
            early_start=data.get("early_start", 0.0),
            early_finish=data.get("early_finish", 0.0),
            late_start=data.get("late_start", 0.0),
            late_finish=data.get("late_finish", 0.0),
        )


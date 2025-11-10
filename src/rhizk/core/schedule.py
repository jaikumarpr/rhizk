"""Schedule model with Critical Path Method (CPM) algorithms.

This module implements the Schedule class, which manages a collection of
activities and their dependencies, performing critical path analysis.
"""

from copy import deepcopy
from datetime import date, datetime
from pathlib import Path
from typing import Optional, Union

from .activity import Activity
from .baseline import Baseline
from .calendar import CalendarDays, CalendarProtocol
from .constraint import ActivityConstraint, ConstraintType
from .dependency import Dependency, DependencyType
from .network import run_cpm, topological_sort
from ..utils.exceptions import CircularDependencyError, ValidationError
from ..utils.serialization import load_json, save_json
from ..utils.validation import validate_id_exists, validate_non_empty_string, validate_unique_id
from ..utils.wbs import validate_wbs_hierarchy, build_wbs_tree


class Schedule:
    """Represents a project schedule with activities and dependencies.
    
    The Schedule class manages a directed acyclic graph (DAG) of activities,
    providing methods for adding activities, defining dependencies, and
    performing critical path analysis using the CPM algorithm.
    
    Args:
        name: Name of the schedule/project
        calendar: Calendar implementation for date calculations (default: CalendarDays)
        
    Example:
        >>> schedule = Schedule(name="Project Alpha")
        >>> schedule.add_activity(id="A1", name="Design", duration=10)
        >>> schedule.add_activity(id="A2", name="Development", duration=20)
        >>> schedule.add_dependency(predecessor="A1", successor="A2")
        >>> schedule.validate()
        >>> print(schedule.get_total_duration())
        30.0
    """
    
    def __init__(
        self,
        name: str,
        calendar: Optional[CalendarProtocol] = None,
    ) -> None:
        """Initialize a new schedule.
        
        Args:
            name: Name of the schedule
            calendar: Calendar for date calculations (default: CalendarDays)
        """
        validate_non_empty_string(name, "Schedule name")
        
        self.name = name
        self.calendar = calendar or CalendarDays()
        self._activities: dict[str, Activity] = {}
        self._validated = False
        self._cpm_calculated = False
        self._baseline: Optional[Baseline] = None
    
    def add_activity(
        self,
        id: str,
        name: str,
        duration: float,
        optimistic: Optional[float] = None,
        most_likely: Optional[float] = None,
        pessimistic: Optional[float] = None,
        predecessors: Optional[list[str]] = None,
        is_milestone: bool = False,
        milestone_type: Optional[str] = None,
        parent_wbs: Optional[str] = None,
        wbs_code: Optional[str] = None,
        is_summary: bool = False,
        constraint_type: Optional[Union[ConstraintType, str]] = None,
        constraint_date: Optional[date] = None,
    ) -> "Schedule":
        """Add an activity to the schedule (builder pattern).
        
        Args:
            id: Unique activity identifier
            name: Activity name
            duration: Baseline duration (days, 0 for milestones)
            optimistic: Optimistic duration for three-point estimation
            most_likely: Most likely duration for three-point estimation
            pessimistic: Pessimistic duration for three-point estimation
            predecessors: List of predecessor activity IDs (legacy v1.0 format)
            is_milestone: True if activity is a milestone
            milestone_type: Optional milestone classification
            parent_wbs: Parent WBS ID for hierarchical structure
            wbs_code: WBS code for this activity (auto-generated if parent_wbs provided)
            constraint_type: Type of date constraint (ConstraintType or string)
            constraint_date: Date when constraint applies
            
        Returns:
            Self for method chaining
            
        Raises:
            ValidationError: If ID is not unique or invalid
            
        Example:
            >>> schedule.add_activity(
            ...     id="M1",
            ...     name="Phase Complete",
            ...     duration=0,
            ...     is_milestone=True,
            ...     constraint_type=ConstraintType.MFO,
            ...     constraint_date=date(2025, 6, 30)
            ... )
        """
        validate_unique_id(id, set(self._activities.keys()), "Activity ID")
        
        # Convert predecessors to Dependency objects (v1.0 compatibility)
        dependency_list = []
        if predecessors:
            dependency_list = [
                Dependency(pred_id, DependencyType.FS, 0.0)
                for pred_id in predecessors
            ]
        
        # Auto-generate WBS code if parent_wbs provided but no wbs_code
        if parent_wbs and not wbs_code:
            wbs_code = self._generate_wbs_code(parent_wbs)
        
        # Create constraint if type and date provided
        constraint = None
        if constraint_type and constraint_date:
            if isinstance(constraint_type, str):
                constraint_type = ConstraintType[constraint_type]
            constraint = ActivityConstraint(constraint_type, constraint_date)
        
        activity = Activity(
            id=id,
            name=name,
            duration=duration,
            optimistic=optimistic,
            most_likely=most_likely,
            pessimistic=pessimistic,
            predecessors=dependency_list,
            successors=[],
            is_milestone=is_milestone,
            milestone_type=milestone_type,
            parent_wbs=parent_wbs,
            wbs_code=wbs_code,
            is_summary=is_summary,
            constraint=constraint,
        )
        
        self._activities[id] = activity
        self._validated = False
        self._cpm_calculated = False
        
        return self
    
    def _generate_wbs_code(self, parent_wbs: str) -> str:
        """Generate next WBS code under parent.
        
        Args:
            parent_wbs: Parent WBS code
            
        Returns:
            Generated WBS code (e.g., "1.2.3")
        """
        # Find all existing children of this parent
        children = [
            act for act in self._activities.values()
            if act.parent_wbs == parent_wbs
        ]
        
        # Generate next sequential code
        next_num = len(children) + 1
        return f"{parent_wbs}.{next_num}"
    
    def add_dependency(
        self,
        predecessor: str,
        successor: str,
        dependency_type: Union[DependencyType, str] = DependencyType.FS,
        lag: float = 0.0,
    ) -> "Schedule":
        """Add a dependency between activities with type and lag.
        
        Args:
            predecessor: ID of predecessor activity
            successor: ID of successor activity
            dependency_type: Type of dependency (FS, SS, FF, SF) - default FS
            lag: Time lag in days (positive = delay, negative = lead)
            
        Returns:
            Self for method chaining
            
        Raises:
            ValidationError: If activity IDs don't exist
            
        Example:
            >>> # Start-to-Start with 5-day lag
            >>> schedule.add_dependency("A1", "A2", DependencyType.SS, lag=5.0)
            >>> # Finish-to-Finish with 2-day lead
            >>> schedule.add_dependency("A1", "A3", DependencyType.FF, lag=-2.0)
        """
        activity_ids = set(self._activities.keys())
        validate_id_exists(predecessor, activity_ids, "Predecessor")
        validate_id_exists(successor, activity_ids, "Successor")
        
        # Convert string to enum if needed
        if isinstance(dependency_type, str):
            dependency_type = DependencyType[dependency_type]
        
        # Create dependency objects
        forward_dep = Dependency(predecessor, dependency_type, lag)
        backward_dep = Dependency(successor, dependency_type, lag)
        
        # Update activity relationships (creating new instances due to immutability)
        pred_activity = self._activities[predecessor]
        succ_activity = self._activities[successor]
        
        # Add to lists if not already present (check by predecessor_id)
        new_successors = list(pred_activity.successors)
        if not any(dep.predecessor_id == successor for dep in new_successors):
            new_successors.append(backward_dep)
        
        new_predecessors = list(succ_activity.predecessors)
        if not any(dep.predecessor_id == predecessor for dep in new_predecessors):
            new_predecessors.append(forward_dep)
        
        # Create updated activities (preserving all v1.1 fields)
        self._activities[predecessor] = Activity(
            id=pred_activity.id,
            name=pred_activity.name,
            duration=pred_activity.duration,
            optimistic=pred_activity.optimistic,
            most_likely=pred_activity.most_likely,
            pessimistic=pred_activity.pessimistic,
            predecessors=pred_activity.predecessors,
            successors=new_successors,
            is_milestone=pred_activity.is_milestone,
            milestone_type=pred_activity.milestone_type,
            parent_wbs=pred_activity.parent_wbs,
            wbs_code=pred_activity.wbs_code,
            is_summary=pred_activity.is_summary,
            constraint=pred_activity.constraint,
            early_start=pred_activity.early_start,
            early_finish=pred_activity.early_finish,
            late_start=pred_activity.late_start,
            late_finish=pred_activity.late_finish,
        )
        
        self._activities[successor] = Activity(
            id=succ_activity.id,
            name=succ_activity.name,
            duration=succ_activity.duration,
            optimistic=succ_activity.optimistic,
            most_likely=succ_activity.most_likely,
            pessimistic=succ_activity.pessimistic,
            predecessors=new_predecessors,
            successors=succ_activity.successors,
            is_milestone=succ_activity.is_milestone,
            milestone_type=succ_activity.milestone_type,
            parent_wbs=succ_activity.parent_wbs,
            wbs_code=succ_activity.wbs_code,
            is_summary=succ_activity.is_summary,
            constraint=succ_activity.constraint,
            early_start=succ_activity.early_start,
            early_finish=succ_activity.early_finish,
            late_start=succ_activity.late_start,
            late_finish=succ_activity.late_finish,
        )
        
        self._validated = False
        self._cpm_calculated = False
        
        return self
    
    def validate(self) -> bool:
        """Validate the schedule for consistency and acyclicity.
        
        Returns:
            True if validation passes
            
        Raises:
            CircularDependencyError: If circular dependencies detected
            ValidationError: If other validation errors found
        """
        # Check for activities
        if not self._activities:
            raise ValidationError("Schedule must contain at least one activity")
        
        # Verify all predecessor/successor references exist (v1.1: use Dependency objects)
        for activity in self._activities.values():
            for pred_dep in activity.predecessors:
                pred_id = pred_dep.predecessor_id
                if pred_id not in self._activities:
                    raise ValidationError(
                        f"Predecessor '{pred_id}' not found",
                        {"activity": activity.id}
                    )
            for succ_dep in activity.successors:
                succ_id = succ_dep.predecessor_id  # Note: stores successor ID
                if succ_id not in self._activities:
                    raise ValidationError(
                        f"Successor '{succ_id}' not found",
                        {"activity": activity.id}
                    )
        
        # Check for circular dependencies using topological sort
        try:
            self._topological_sort()
        except CircularDependencyError:
            raise
        
        self._validated = True
        return True
    
    def _topological_sort(self) -> list[str]:
        """Perform topological sort using the shared network utility."""
        return topological_sort(self._activities)
    
    def _calculate_cpm(self) -> None:
        """Calculate Critical Path Method values for all activities.
        
        This performs forward and backward passes to compute early/late
        start/finish times for all activities, supporting:
        - All 4 dependency types: FS, SS, FF, SF
        - Positive and negative lags
        - Activity constraints (SNET, SLAT, FNET, FLAT, MSO, MFO)
        """
        if not self._validated:
            self.validate()
        
        topo_order = self._topological_sort()
        result = run_cpm(self._activities, topo_order=topo_order)
        self._activities = result.activities
        self._cpm_calculated = True
    
    
    def get_critical_path(self) -> list[str]:
        """Get the critical path (activities with zero float).
        
        Returns:
            List of activity IDs on the critical path
        """
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        return [
            activity.id
            for activity in self._activities.values()
            if activity.is_critical
        ]
    
    def get_total_duration(self) -> float:
        """Calculate total project duration (baseline).
        
        Returns:
            Project duration in days
        """
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        return max(
            activity.early_finish
            for activity in self._activities.values()
        )
    
    def get_activity(self, activity_id: str) -> Activity:
        """Get activity by ID with detailed information.
        
        Args:
            activity_id: Activity ID
            
        Returns:
            Activity instance
            
        Raises:
            ValidationError: If activity not found
        """
        if activity_id not in self._activities:
            raise ValidationError(
                f"Activity not found: {activity_id}",
                {"available_ids": list(self._activities.keys())[:10]}
            )
        
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        return self._activities[activity_id]
    
    def get_all_activities(self) -> dict[str, Activity]:
        """Get all activities in the schedule.
        
        Returns:
            Dictionary mapping activity IDs to Activity instances
        """
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        return deepcopy(self._activities)
    
    def set_baseline(self, name: str = "Baseline") -> None:
        """Save current schedule state as baseline for variance tracking.
        
        This creates an immutable snapshot of the current schedule state,
        including all CPM calculations. Use this to compare planned vs actual.
        
        Args:
            name: Name for the baseline (e.g., "Approved Baseline", "Contract Award")
            
        Example:
            >>> schedule.set_baseline("Initial Plan")
            >>> # ... make changes ...
            >>> variance = schedule.calculate_variance_to_baseline()
        """
        # Ensure CPM is calculated
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        # Create deep copy of activities
        activities_snapshot = deepcopy(self._activities)
        
        # Create baseline
        self._baseline = Baseline(
            name=name,
            timestamp=datetime.now(),
            activities=activities_snapshot,
            total_duration=self.get_total_duration()
        )
    
    def get_baseline(self) -> Optional[Baseline]:
        """Get the current baseline snapshot.
        
        Returns:
            Baseline instance or None if no baseline set
        """
        return self._baseline
    
    def clear_baseline(self) -> None:
        """Remove the current baseline."""
        self._baseline = None
    
    def calculate_variance_to_baseline(self) -> dict[str, dict[str, float]]:
        """Calculate variance between current schedule and baseline.
        
        Returns dictionary of variances for each activity:
        - duration_variance: Change in duration (positive = longer)
        - start_variance: Change in early start (positive = later)
        - finish_variance: Change in early finish (positive = later)
        
        Returns:
            Dictionary mapping activity ID to variance dict
            
        Raises:
            ValidationError: If no baseline set
            
        Example:
            >>> variance = schedule.calculate_variance_to_baseline()
            >>> print(variance["A1"]["duration_variance"])
            2.5  # Activity A1 is 2.5 days longer than baseline
        """
        if not self._baseline:
            raise ValidationError(
                "No baseline set. Call set_baseline() first.",
                {}
            )
        
        # Ensure CPM is calculated for current schedule
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        variances = {}
        for activity_id, current_activity in self._activities.items():
            variance = self._baseline.calculate_variance(current_activity)
            if variance:  # Only include if activity exists in baseline
                variances[activity_id] = variance
        
        return variances
    
    def get_wbs_children(self, wbs_id: str) -> list[str]:
        """Get all child activity IDs under a WBS node.
        
        Args:
            wbs_id: WBS code or activity ID of parent node
            
        Returns:
            List of activity IDs that are children of this WBS node
            
        Example:
            >>> children = schedule.get_wbs_children("1.2")
            >>> print(children)
            ['A3', 'A4', 'A5']
        """
        children = []
        
        # Resolve wbs_id to actual WBS code if it's an activity ID
        parent_wbs = wbs_id
        if wbs_id in self._activities:
            parent_activity = self._activities[wbs_id]
            if parent_activity.wbs_code:
                parent_wbs = parent_activity.wbs_code
        
        # Find all activities with this parent
        for activity in self._activities.values():
            if activity.parent_wbs == parent_wbs or (
                activity.wbs_code and
                activity.wbs_code.startswith(parent_wbs + ".") and
                activity.wbs_code.count(".") == parent_wbs.count(".") + 1
            ):
                children.append(activity.id)
        
        return children
    
    def get_wbs_tree(self, root_wbs: Optional[str] = None) -> dict:
        """Get WBS hierarchy as a tree structure.
        
        Args:
            root_wbs: Root WBS code to start from (None = all roots)
            
        Returns:
            Nested dictionary representing WBS tree with structure:
            {
                "wbs_code": "1",
                "activity_id": "A1",
                "name": "Phase 1",
                "children": [...]
            }
            
        Example:
            >>> tree = schedule.get_wbs_tree("1")
            >>> print(tree["children"])
        """
        if root_wbs:
            return build_wbs_tree(self._activities, root_wbs)
        
        # Find all root WBS codes (no parent)
        roots = []
        for activity in self._activities.values():
            if activity.wbs_code and not activity.parent_wbs:
                if activity.wbs_code not in [r["wbs_code"] for r in roots]:
                    roots.append(build_wbs_tree(self._activities, activity.wbs_code))
        
        return {"roots": roots}
    
    def calculate_wbs_rollup(self) -> dict[str, float]:
        """Calculate rolled-up durations for WBS summary tasks.
        
        For summary tasks (is_summary=True), calculates duration as the
        difference between earliest child start and latest child finish.
        
        Returns:
            Dictionary mapping activity ID to rolled-up duration
            
        Example:
            >>> rollup = schedule.calculate_wbs_rollup()
            >>> print(rollup["SUMMARY1"])
            25.5  # Total span of all children
        """
        if not self._cpm_calculated:
            self._calculate_cpm()
        
        rollup = {}
        
        # Find all summary tasks
        for activity in self._activities.values():
            if activity.is_summary:
                children = self.get_wbs_children(activity.id)
                
                if children:
                    # Calculate min early start and max early finish of children
                    child_activities = [self._activities[cid] for cid in children]
                    min_start = min(c.early_start for c in child_activities)
                    max_finish = max(c.early_finish for c in child_activities)
                    rolled_duration = max_finish - min_start
                    
                    rollup[activity.id] = rolled_duration
                else:
                    rollup[activity.id] = 0.0
        
        return rollup
    
    def validate_wbs(self) -> bool:
        """Validate WBS hierarchy consistency.
        
        Returns:
            True if WBS is valid
            
        Raises:
            ValidationError: If WBS hierarchy has issues
        """
        validate_wbs_hierarchy(self._activities)
        return True
    
    def save(self, file_path: Union[str, Path]) -> None:
        """Save schedule to JSON file.
        
        Args:
            file_path: Path to output file
        """
        data = {
            "name": self.name,
            "activities": [
                activity.to_dict()
                for activity in self._activities.values()
            ],
        }
        save_json(data, file_path)
    
    @classmethod
    def load(cls, file_path: Union[str, Path]) -> "Schedule":
        """Load schedule from JSON file.
        
        Args:
            file_path: Path to input file
            
        Returns:
            Schedule instance
        """
        data = load_json(file_path)
        
        schedule = cls(name=data["name"])
        
        # Load activities
        for activity_data in data["activities"]:
            activity = Activity.from_dict(activity_data)
            schedule._activities[activity.id] = activity
        
        # Validate and calculate CPM
        schedule.validate()
        
        return schedule

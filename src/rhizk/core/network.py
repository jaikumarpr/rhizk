"""Shared CPM/network analysis utilities.

This module provides a single implementation of the Critical Path Method (CPM)
logic that can be reused by both the deterministic schedule analyzer and the
Monte Carlo simulation engine.
"""

from collections import deque
from dataclasses import dataclass
from datetime import date
from typing import Mapping, Optional, Sequence

from .activity import Activity
from .constraint import ConstraintType
from .dependency import DependencyType
from ..utils.exceptions import CircularDependencyError


@dataclass(frozen=True)
class CPMResult:
    """Result of a CPM calculation."""

    activities: dict[str, Activity]
    project_duration: float
    critical_path: list[str]


def run_cpm(
    activities: Mapping[str, Activity],
    topo_order: Optional[Sequence[str]] = None,
    duration_overrides: Optional[Mapping[str, float]] = None,
) -> CPMResult:
    """Run Critical Path Method analysis on the provided activities.

    Args:
        activities: Mapping of activity ids to Activity definitions.
        topo_order: Optional topological order to reuse (saves recomputation).
        duration_overrides: Optional mapping of activity id to duration used
            for this run (e.g., sampled durations). Defaults to the activity's
            own duration.

    Returns:
        CPMResult containing updated activities, project duration, and critical path.
    """
    topo_order = list(topo_order) if topo_order is not None else topological_sort(activities)
    overrides = dict(duration_overrides or {})

    # Work on a shallow copy so the caller's mapping is not mutated.
    working_activities: dict[str, Activity] = {aid: act for aid, act in activities.items()}

    def get_duration(activity_id: str) -> float:
        if working_activities[activity_id].is_summary:
            return 0.0
        return overrides.get(activity_id, working_activities[activity_id].duration)

    # Forward pass.
    for activity_id in topo_order:
        activity = working_activities[activity_id]
        duration = get_duration(activity_id)
        early_start = 0.0

        if activity.constraint and activity.constraint.applies_to_start():
            constraint_days = _date_to_days(activity.constraint.constraint_date)
            if activity.constraint.constraint_type == ConstraintType.SNET:
                early_start = max(0.0, constraint_days)
            elif activity.constraint.constraint_type == ConstraintType.MSO:
                early_start = constraint_days

        for dep in activity.predecessors:
            pred = working_activities[dep.predecessor_id]
            if dep.dependency_type == DependencyType.FS:
                early_start = max(early_start, pred.early_finish + dep.lag)
            elif dep.dependency_type == DependencyType.SS:
                early_start = max(early_start, pred.early_start + dep.lag)
            elif dep.dependency_type == DependencyType.FF:
                desired_finish = pred.early_finish + dep.lag
                early_start = max(early_start, desired_finish - duration)
            elif dep.dependency_type == DependencyType.SF:
                desired_finish = pred.early_start + dep.lag
                early_start = max(early_start, desired_finish - duration)

        early_finish = early_start + duration

        if activity.constraint and activity.constraint.applies_to_finish():
            constraint_days = _date_to_days(activity.constraint.constraint_date)
            if activity.constraint.constraint_type == ConstraintType.FNET:
                early_finish = max(early_finish, constraint_days)
                early_start = early_finish - duration
            elif activity.constraint.constraint_type == ConstraintType.MFO:
                early_finish = constraint_days
                early_start = early_finish - duration

        working_activities[activity_id] = activity.with_cpm_values(
            early_start=early_start,
            early_finish=early_finish,
            late_start=activity.late_start,
            late_finish=activity.late_finish,
        )

    project_end = max(act.early_finish for act in working_activities.values())

    # Backward pass.
    for activity_id in reversed(topo_order):
        activity = working_activities[activity_id]
        duration = get_duration(activity_id)
        late_finish = project_end

        if activity.constraint and activity.constraint.applies_to_finish():
            constraint_days = _date_to_days(activity.constraint.constraint_date)
            if activity.constraint.constraint_type == ConstraintType.FLAT:
                late_finish = min(late_finish, constraint_days)
            elif activity.constraint.constraint_type == ConstraintType.MFO:
                late_finish = constraint_days

        for succ_dep in activity.successors:
            succ = working_activities[succ_dep.predecessor_id]
            lag = succ_dep.lag

            if succ_dep.dependency_type == DependencyType.FS:
                late_finish = min(late_finish, succ.late_start - lag)
            elif succ_dep.dependency_type == DependencyType.SS:
                late_start_from_ss = succ.late_start - lag
                late_finish = min(late_finish, late_start_from_ss + duration)
            elif succ_dep.dependency_type == DependencyType.FF:
                late_finish = min(late_finish, succ.late_finish - lag)
            elif succ_dep.dependency_type == DependencyType.SF:
                late_start_from_sf = succ.late_finish - lag
                late_finish = min(late_finish, late_start_from_sf + duration)

        late_start = late_finish - duration

        if activity.constraint and activity.constraint.applies_to_start():
            constraint_days = _date_to_days(activity.constraint.constraint_date)
            if activity.constraint.constraint_type == ConstraintType.SLAT:
                late_start = min(late_start, constraint_days)
                late_finish = late_start + duration
            elif activity.constraint.constraint_type == ConstraintType.MSO:
                late_start = constraint_days
                late_finish = late_start + duration

        working_activities[activity_id] = activity.with_cpm_values(
            early_start=activity.early_start,
            early_finish=activity.early_finish,
            late_start=late_start,
            late_finish=late_finish,
        )

    critical_path = [
        activity.id
        for activity in working_activities.values()
        if activity.is_critical
    ]

    return CPMResult(
        activities=working_activities,
        project_duration=project_end,
        critical_path=critical_path,
    )


def topological_sort(activities: Mapping[str, Activity]) -> list[str]:
    """Perform topological sort and raise if a cycle is detected."""
    in_degree = {aid: 0 for aid in activities}
    for activity in activities.values():
        for succ_dep in activity.successors:
            succ_id = succ_dep.predecessor_id
            if succ_id not in in_degree:
                continue
            in_degree[succ_id] += 1

    queue: deque[str] = deque([aid for aid, degree in in_degree.items() if degree == 0])
    topo_order: list[str] = []

    while queue:
        current = queue.popleft()
        topo_order.append(current)
        for succ_dep in activities[current].successors:
            succ_id = succ_dep.predecessor_id
            if succ_id not in in_degree:
                continue
            in_degree[succ_id] -= 1
            if in_degree[succ_id] == 0:
                queue.append(succ_id)

    if len(topo_order) != len(activities):
        remaining = set(activities.keys()) - set(topo_order)
        raise CircularDependencyError(
            "Circular dependency detected in schedule",
            {"activities_in_cycle": list(remaining)},
        )

    return topo_order


def _date_to_days(target_date: date) -> float:
    """Convert a date to days from an arbitrary reference point."""
    return float(target_date.toordinal())

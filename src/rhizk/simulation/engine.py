"""Core simulation engine for Monte Carlo iterations.

This module contains the stateless simulation functions that can be
executed in parallel across multiple processes.
"""

from dataclasses import dataclass
from typing import Optional

import numpy as np

from ..core.activity import Activity
from ..core.network import run_cpm
from ..risk.risk import Risk
from .batch import BatchResult
from .sampler import DurationSampler


@dataclass
class ScheduleSnapshot:
    """Immutable snapshot of schedule state for parallel processing.
    
    Attributes:
        activities: Dictionary of activities
        topological_order: Pre-computed topological sort
    """
    activities: dict[str, Activity]
    topological_order: list[str]


@dataclass
class RiskSnapshot:
    """Immutable snapshot of risk register state.
    
    Attributes:
        risks: Dictionary of risks
        activity_risks: Mapping of activity IDs to risk lists
    """
    risks: dict[str, Risk]
    activity_risks: dict[str, list[str]]


def simulate_single_iteration(
    schedule: ScheduleSnapshot,
    risk_snapshot: Optional[RiskSnapshot],
    sampler: DurationSampler,
) -> tuple[float, dict[str, float], list[str]]:
    """Simulate a single Monte Carlo iteration.

    Args:
        schedule: Schedule snapshot
        risk_snapshot: Optional risk snapshot
        sampler: Duration sampler

    Returns:
        Tuple of (project_duration, activity_durations, critical_path)
    """
    activity_durations: dict[str, float] = {}

    # Sample durations for all activities
    for activity_id in schedule.topological_order:
        definition = schedule.activities[activity_id]

        if definition.is_summary:
            activity_durations[activity_id] = 0.0
            continue

        if definition.has_three_point_estimate:
            base_duration = sampler.sample_three_point_batch(definition, size=1)[0]
        else:
            base_duration = definition.duration

        if risk_snapshot:
            risks_for_activity = [
                risk_snapshot.risks[rid]
                for rid in risk_snapshot.activity_risks.get(activity_id, [])
            ]
            if risks_for_activity:
                occurrences = sampler.sample_risk_events_batch(risks_for_activity, size=1)[0]
                for idx, risk in enumerate(risks_for_activity):
                    if occurrences[idx]:
                        base_duration += risk.calculate_impact(base_duration)

        activity_durations[activity_id] = base_duration

    cpm_result = run_cpm(
        schedule.activities,
        topo_order=schedule.topological_order,
        duration_overrides=activity_durations,
    )

    return cpm_result.project_duration, activity_durations, cpm_result.critical_path


def simulate_batch(
    schedule: ScheduleSnapshot,
    risk_snapshot: Optional[RiskSnapshot],
    iterations: int,
    seed: Optional[int] = None,
) -> BatchResult:
    """Simulate a batch of Monte Carlo iterations.
    
    This function is stateless and picklable, making it suitable for
    multiprocessing execution.
    
    Args:
        schedule: Schedule snapshot
        risk_snapshot: Optional risk snapshot
        iterations: Number of iterations to simulate
        seed: Optional random seed
        
    Returns:
        BatchResult with aggregated simulation data
    """
    sampler = DurationSampler(seed=seed)
    
    # Pre-allocate arrays
    durations = np.zeros(iterations)
    duration_records: dict[str, list[float]] = {
        aid: [] for aid in schedule.activities
    }
    criticality_counts: dict[str, int] = {
        aid: 0 for aid in schedule.activities
    }
    
    # Run iterations
    for i in range(iterations):
        project_duration, activity_durations, critical_path = simulate_single_iteration(
            schedule, risk_snapshot, sampler
        )
        
        # Store project duration
        durations[i] = project_duration
        
        # Store activity durations
        for activity_id, duration in activity_durations.items():
            duration_records[activity_id].append(duration)
        
        # Update criticality counts
        for activity_id in critical_path:
            criticality_counts[activity_id] += 1
    
    # Convert duration records to numpy arrays
    duration_records_np = {
        aid: np.array(durations_list)
        for aid, durations_list in duration_records.items()
    }
    
    return BatchResult(
        durations=durations,
        duration_records=duration_records_np,
        criticality_counts=criticality_counts,
    )

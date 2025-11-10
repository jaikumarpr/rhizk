"""Criticality index analysis for schedule risk.

This module calculates the criticality index, which measures how often
each activity appears on the critical path across all simulations.
"""

from typing import Optional

from ..simulation.results import SimulationResults


def calculate_criticality(
    results: SimulationResults,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Calculate criticality index for all activities.
    
    The criticality index is the percentage of simulation iterations in
    which an activity was on the critical path. High criticality indicates
    the activity frequently determines project completion time.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary mapping activity IDs to criticality data:
        {
            "activity_id": {
                "name": "Activity Name",
                "criticality": 0.85,  # Fraction of iterations on critical path
            }
        }
        Sorted by criticality (highest first)
        
    Example:
        >>> results = SimulationResults(...)
        >>> criticality = calculate_criticality(results)
        >>> for activity_id, data in criticality.items():
        ...     print(f"{activity_id}: {data['criticality']:.1%}")
    """
    criticality_counts = results.get_criticality_counts()
    total_iterations = results.iterations
    
    criticality_results = {}
    
    for activity_id, count in criticality_counts.items():
        criticality_index = count / total_iterations
        activity_name = activity_names.get(activity_id, activity_id) if activity_names else activity_id
        
        criticality_results[activity_id] = {
            "name": activity_name,
            "criticality": float(criticality_index),
        }
    

    sorted_results = dict(
        sorted(
            criticality_results.items(),
            key=lambda x: x[1]["criticality"],
            reverse=True
        )
    )
    
    return sorted_results


def get_critical_activities(
    results: SimulationResults,
    threshold: float = 0.5,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Get activities above a criticality threshold.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        threshold: Minimum criticality to include (0.0 to 1.0)
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary with activities meeting threshold
    """
    all_criticality = calculate_criticality(results, activity_names)
    
    return {
        activity_id: data
        for activity_id, data in all_criticality.items()
        if data["criticality"] >= threshold
    }


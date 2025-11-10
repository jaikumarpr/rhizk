"""Significance index analysis for schedule risk.

This module calculates the significance index, which identifies activities
that consume the most time relative to total project duration.
"""

from typing import Optional

import numpy as np

from ..simulation.results import SimulationResults


def calculate_significance(
    results: SimulationResults,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Calculate significance index for all activities.
    
    The significance index is the ratio of mean activity duration to mean
    project duration. It identifies activities that consume the most time
    relative to the overall project, regardless of criticality.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary mapping activity IDs to significance data:
        {
            "activity_id": {
                "name": "Activity Name",
                "significance": 0.25,  # Ratio of activity to project duration
                "mean_duration": 12.5,  # Mean activity duration
            }
        }
        Sorted by significance (highest first)
        
    Example:
        >>> results = SimulationResults(...)
        >>> significance = calculate_significance(results)
        >>> for activity_id, data in significance.items():
        ...     print(f"{activity_id}: {data['significance']:.1%}")
    """
    duration_records = results.get_duration_records()
    mean_project_duration = results.mean_duration
    
    significance_results = {}
    
    for activity_id, activity_durations in duration_records.items():
        mean_activity_duration = float(np.mean(activity_durations))
        significance_index = mean_activity_duration / mean_project_duration
        activity_name = activity_names.get(activity_id, activity_id) if activity_names else activity_id
        
        significance_results[activity_id] = {
            "name": activity_name,
            "significance": float(significance_index),
            "mean_duration": mean_activity_duration,
        }
    
    # Sort by significance (descending)
    sorted_results = dict(
        sorted(
            significance_results.items(),
            key=lambda x: x[1]["significance"],
            reverse=True
        )
    )
    
    return sorted_results


def get_top_time_consumers(
    results: SimulationResults,
    top_n: int = 10,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Get top N activities by time consumption.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        top_n: Number of top activities to return
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary with top N activities by significance
    """
    all_significance = calculate_significance(results, activity_names)
    
    return dict(list(all_significance.items())[:top_n])


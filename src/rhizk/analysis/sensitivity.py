"""Sensitivity analysis for schedule risk.

This module implements sensitivity analysis using Pearson correlation
to identify which activities have the strongest relationship with
overall project duration.
"""

from typing import Optional

import numpy as np

from ..simulation.results import SimulationResults


def calculate_sensitivity(
    results: SimulationResults,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Calculate sensitivity analysis (correlation with project duration).
    
    Sensitivity analysis identifies activities whose duration variation
    has the strongest correlation with project duration variation. High
    correlation indicates the activity is a significant schedule driver.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary mapping activity IDs to sensitivity data:
        {
            "activity_id": {
                "name": "Activity Name",
                "correlation": 0.85,  # Pearson correlation coefficient
            }
        }
        Sorted by absolute correlation (highest first)
        
    Example:
        >>> results = SimulationResults(...)
        >>> sensitivity = calculate_sensitivity(results)
        >>> for activity_id, data in sensitivity.items():
        ...     print(f"{activity_id}: {data['correlation']:.3f}")
    """
    duration_records = results.get_duration_records()
    project_durations = results.durations
    
    sensitivity_results = {}
    
    for activity_id, activity_durations in duration_records.items():
        
        correlation = np.corrcoef(activity_durations, project_durations)[0, 1]
        

        if np.isnan(correlation):
            correlation = 0.0
        
        activity_name = activity_names.get(activity_id, activity_id) if activity_names else activity_id
        
        sensitivity_results[activity_id] = {
            "name": activity_name,
            "correlation": float(correlation),
        }
    
    # Sort by absolute correlation (descending)
    sorted_results = dict(
        sorted(
            sensitivity_results.items(),
            key=lambda x: abs(x[1]["correlation"]),
            reverse=True
        )
    )
    
    return sorted_results


def get_top_sensitivity_drivers(
    results: SimulationResults,
    top_n: int = 10,
    activity_names: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, float]]:
    """Get top N activities by sensitivity.
    
    Args:
        results: SimulationResults from Monte Carlo simulation
        top_n: Number of top activities to return
        activity_names: Optional mapping of activity IDs to display names
        
    Returns:
        Dictionary with top N activities by sensitivity
    """
    all_sensitivity = calculate_sensitivity(results, activity_names)
    
    return dict(list(all_sensitivity.items())[:top_n])


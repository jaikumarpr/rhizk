"""Export utilities for simulation results.

This module provides functions to export simulation results to various
formats (CSV, JSON) for further analysis or reporting.
"""

import csv
import json
from pathlib import Path
from typing import Optional, Union

from ..analysis import calculate_criticality, calculate_sensitivity, calculate_significance
from ..simulation.results import SimulationResults


def export_to_csv(
    results: SimulationResults,
    output_path: Union[str, Path],
    include_analysis: bool = True,
    activity_names: Optional[dict[str, str]] = None,
) -> None:
    """Export simulation results to CSV files.
    
    Creates multiple CSV files:
    - {output_path}_summary.csv: Summary statistics
    - {output_path}_durations.csv: All project durations
    - {output_path}_analysis.csv: Sensitivity/criticality/significance
    
    Args:
        results: SimulationResults to export
        output_path: Base path for output files
        include_analysis: Whether to include analysis results
        activity_names: Optional mapping of activity IDs to display names
    """
    output_path = Path(output_path)
    base_name = output_path.stem
    parent_dir = output_path.parent
    
    # Export summary statistics
    summary_path = parent_dir / f"{base_name}_summary.csv"
    with open(summary_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Metric', 'Value'])
        writer.writerow(['Schedule Name', results.schedule_name])
        writer.writerow(['Iterations', results.iterations])
        writer.writerow(['Mean Duration', f'{results.mean_duration:.2f}'])
        writer.writerow(['Std Deviation', f'{results.std_deviation:.2f}'])
        writer.writerow(['Min Duration', f'{results.min_duration:.2f}'])
        writer.writerow(['Max Duration', f'{results.max_duration:.2f}'])
        writer.writerow(['P50', f'{results.p50:.2f}'])
        writer.writerow(['P80', f'{results.p80:.2f}'])
        writer.writerow(['P90', f'{results.p90:.2f}'])
        writer.writerow(['Timestamp', results.timestamp.isoformat()])
        if results.seed is not None:
            writer.writerow(['Seed', results.seed])
    
    # Export all durations
    durations_path = parent_dir / f"{base_name}_durations.csv"
    with open(durations_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Iteration', 'Duration'])
        for idx, duration in enumerate(results.durations, 1):
            writer.writerow([idx, f'{duration:.2f}'])
    
    # Export analysis if requested
    if include_analysis:
        sensitivity = calculate_sensitivity(results, activity_names)
        criticality = calculate_criticality(results, activity_names)
        significance = calculate_significance(results, activity_names)
        
        analysis_path = parent_dir / f"{base_name}_analysis.csv"
        with open(analysis_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Activity ID',
                'Activity Name',
                'Sensitivity (Correlation)',
                'Criticality Index',
                'Significance Index',
                'Mean Duration'
            ])
            
            # Combine all metrics
            all_activities = set(sensitivity.keys()) | set(criticality.keys()) | set(significance.keys())
            
            for activity_id in all_activities:
                sens = sensitivity.get(activity_id, {})
                crit = criticality.get(activity_id, {})
                sign = significance.get(activity_id, {})
                
                writer.writerow([
                    activity_id,
                    sens.get('name', activity_id),
                    f"{sens.get('correlation', 0):.4f}",
                    f"{crit.get('criticality', 0):.4f}",
                    f"{sign.get('significance', 0):.4f}",
                    f"{sign.get('mean_duration', 0):.2f}",
                ])


def export_to_json(
    results: SimulationResults,
    output_path: Union[str, Path],
    include_durations: bool = False,
    include_analysis: bool = True,
    activity_names: Optional[dict[str, str]] = None,
) -> None:
    """Export simulation results to JSON file.
    
    Args:
        results: SimulationResults to export
        output_path: Path to output JSON file
        include_durations: Whether to include all duration data (can be large)
        include_analysis: Whether to include analysis results
        activity_names: Optional mapping of activity IDs to display names
    """
    data = {
        'summary': results.summary(),
    }
    
    if include_durations:
        data['durations'] = results.durations.tolist()
        data['duration_records'] = {
            aid: durations.tolist()
            for aid, durations in results.get_duration_records().items()
        }
    
    if include_analysis:
        data['analysis'] = {
            'sensitivity': calculate_sensitivity(results, activity_names),
            'criticality': calculate_criticality(results, activity_names),
            'significance': calculate_significance(results, activity_names),
        }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


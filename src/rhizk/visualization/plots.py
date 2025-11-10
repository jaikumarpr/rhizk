"""Plotting functions for schedule risk analysis.

This module provides matplotlib-based plotting functions for visualizing
simulation results, including histograms, S-curves, and tornado charts.
"""

from pathlib import Path
from typing import Optional, Union

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import interp1d

from ..analysis import calculate_criticality, calculate_sensitivity
from ..simulation.results import SimulationResults


def plot_histogram(
    results: SimulationResults,
    bins: int = 50,
    show: bool = False,
    save_path: Optional[Union[str, Path]] = None,
    figsize: tuple[float, float] = (10, 6),
) -> plt.Figure:
    """Plot histogram of project duration distribution.
    
    Creates a histogram showing the distribution of project durations
    with vertical lines indicating P50, P80, and P90 percentiles.
    
    Args:
        results: SimulationResults to plot
        bins: Number of histogram bins
        show: Whether to display the plot
        save_path: Optional path to save the plot
        figsize: Figure size (width, height) in inches
        
    Returns:
        Matplotlib Figure object
        
    Example:
        >>> results = SimulationResults(...)
        >>> fig = plot_histogram(results, save_path="histogram.png")
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    durations = results.durations
    
    # Plot histogram
    ax.hist(
        durations,
        bins=bins,
        alpha=0.7,
        color='skyblue',
        edgecolor='black',
        density=True
    )
    
    # Add vertical lines for percentiles
    ax.axvline(
        results.p50,
        color='green',
        linestyle='--',
        linewidth=2,
        label=f'P50: {results.p50:.1f}'
    )
    ax.axvline(
        results.p80,
        color='orange',
        linestyle='--',
        linewidth=2,
        label=f'P80: {results.p80:.1f}'
    )
    ax.axvline(
        results.p90,
        color='red',
        linestyle='--',
        linewidth=2,
        label=f'P90: {results.p90:.1f}'
    )
    
    # Labels and title
    ax.set_xlabel('Project Duration (days)', fontsize=12)
    ax.set_ylabel('Probability Density', fontsize=12)
    ax.set_title(
        f'Project Duration Distribution - {results.schedule_name}\n'
        f'Mean: {results.mean_duration:.1f} days, Std: {results.std_deviation:.1f} days',
        fontsize=14,
        fontweight='bold'
    )
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save if path provided
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
    
    # Show if requested
    if show:
        plt.show()
    
    return fig


def plot_s_curve(
    results: SimulationResults,
    show: bool = False,
    save_path: Optional[Union[str, Path]] = None,
    figsize: tuple[float, float] = (10, 6),
) -> plt.Figure:
    """Plot S-curve (cumulative distribution function) of project duration.
    
    Creates a smooth S-curve showing the cumulative probability of
    project completion by any given duration.
    
    Args:
        results: SimulationResults to plot
        show: Whether to display the plot
        save_path: Optional path to save the plot
        figsize: Figure size (width, height) in inches
        
    Returns:
        Matplotlib Figure object
        
    Example:
        >>> results = SimulationResults(...)
        >>> fig = plot_s_curve(results, save_path="s_curve.png")
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Calculate histogram and CDF
    counts, bin_edges = np.histogram(results.durations, bins=50)
    cumulative_counts = np.cumsum(counts)
    cumulative_probabilities = cumulative_counts / cumulative_counts[-1]
    
    bin_edges_cdf = bin_edges[:-1]
    
    # Interpolate for smooth curve
    interpolation_function = interp1d(
        bin_edges_cdf,
        cumulative_probabilities,
        kind='cubic',
        fill_value='extrapolate'
    )
    
    x_smooth = np.linspace(bin_edges_cdf.min(), bin_edges_cdf.max(), 500)
    y_smooth = interpolation_function(x_smooth)
    
    # Clip to valid probability range
    y_smooth = np.clip(y_smooth, 0, 1)
    
    # Plot S-curve
    ax.plot(x_smooth, y_smooth, linewidth=2, color='blue', label='Cumulative Probability')
    
    # Add horizontal lines for key percentiles
    ax.axhline(0.5, color='green', linestyle=':', alpha=0.5, label='P50')
    ax.axhline(0.8, color='orange', linestyle=':', alpha=0.5, label='P80')
    ax.axhline(0.9, color='red', linestyle=':', alpha=0.5, label='P90')
    
    # Add vertical lines for durations
    ax.axvline(results.p50, color='green', linestyle='--', alpha=0.5)
    ax.axvline(results.p80, color='orange', linestyle='--', alpha=0.5)
    ax.axvline(results.p90, color='red', linestyle='--', alpha=0.5)
    
    # Labels and title
    ax.set_xlabel('Project Duration (days)', fontsize=12)
    ax.set_ylabel('Cumulative Probability', fontsize=12)
    ax.set_title(
        f'Project Completion S-Curve - {results.schedule_name}',
        fontsize=14,
        fontweight='bold'
    )
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0, 1)
    
    plt.tight_layout()
    
    # Save if path provided
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
    
    # Show if requested
    if show:
        plt.show()
    
    return fig


def plot_tornado(
    results: SimulationResults,
    metric: str = 'sensitivity',
    top_n: int = 10,
    activity_names: Optional[dict[str, str]] = None,
    show: bool = False,
    save_path: Optional[Union[str, Path]] = None,
    figsize: tuple[float, float] = (10, 8),
) -> plt.Figure:
    """Plot tornado chart showing top schedule drivers.
    
    Creates a horizontal bar chart (tornado chart) showing the top
    activities by sensitivity, criticality, or significance.
    
    Args:
        results: SimulationResults to plot
        metric: Metric to plot ('sensitivity', 'criticality', or 'significance')
        top_n: Number of top activities to show
        activity_names: Optional mapping of activity IDs to display names
        show: Whether to display the plot
        save_path: Optional path to save the plot
        figsize: Figure size (width, height) in inches
        
    Returns:
        Matplotlib Figure object
        
    Example:
        >>> results = SimulationResults(...)
        >>> fig = plot_tornado(results, metric='sensitivity', top_n=10)
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Calculate metrics
    if metric == 'sensitivity':
        from ..analysis.sensitivity import calculate_sensitivity
        data = calculate_sensitivity(results, activity_names)
        value_key = 'correlation'
        title = 'Schedule Sensitivity Analysis'
        xlabel = 'Correlation with Project Duration'
    elif metric == 'criticality':
        from ..analysis.criticality import calculate_criticality
        data = calculate_criticality(results, activity_names)
        value_key = 'criticality'
        title = 'Schedule Criticality Index'
        xlabel = 'Criticality Index (Probability on Critical Path)'
    elif metric == 'significance':
        from ..analysis.significance import calculate_significance
        data = calculate_significance(results, activity_names)
        value_key = 'significance'
        title = 'Schedule Significance Index'
        xlabel = 'Significance Index (Ratio to Project Duration)'
    else:
        raise ValueError(f"Unknown metric: {metric}. Must be 'sensitivity', 'criticality', or 'significance'")
    
    # Get top N activities
    top_activities = list(data.items())[:top_n]
    
    # Extract names and values
    names = [item[1]['name'] for item in top_activities]
    values = [item[1][value_key] for item in top_activities]
    
    # Reverse for top-to-bottom display
    names = names[::-1]
    values = values[::-1]
    
    # Create horizontal bar chart
    colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(values)))
    bars = ax.barh(names, values, color=colors, edgecolor='black')
    
    # Add value labels
    for bar, value in zip(bars, values):
        width = bar.get_width()
        label_x = width
        ax.text(
            label_x,
            bar.get_y() + bar.get_height() / 2,
            f' {value:.3f}',
            va='center',
            fontsize=9
        )
    
    # Labels and title
    ax.set_xlabel(xlabel, fontsize=12)
    ax.set_ylabel('Activity', fontsize=12)
    ax.set_title(
        f'{title} - {results.schedule_name}\n(Top {len(names)} Activities)',
        fontsize=14,
        fontweight='bold'
    )
    ax.grid(True, axis='x', alpha=0.3)
    
    plt.tight_layout()
    
    # Save if path provided
    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches='tight')
    
    # Show if requested
    if show:
        plt.show()
    
    return fig


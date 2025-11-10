"""Batch processing utilities for parallel simulation.

This module provides utilities for chunking workloads and aggregating
results across multiple workers in parallel execution.
"""

import os
from dataclasses import dataclass
from typing import Any, Iterator

import numpy as np


@dataclass
class BatchResult:
    """Results from a batch of simulation iterations.
    
    Attributes:
        durations: Array of project durations for this batch
        duration_records: Dict mapping activity IDs to duration arrays
        criticality_counts: Dict mapping activity IDs to criticality counts
    """
    durations: np.ndarray
    duration_records: dict[str, np.ndarray]
    criticality_counts: dict[str, int]


def chunk_workload(
    total_iterations: int,
    chunk_size: int,
) -> Iterator[tuple[int, int]]:
    """Split workload into chunks for parallel processing.
    
    Args:
        total_iterations: Total number of iterations to process
        chunk_size: Maximum number of iterations per chunk
        
    Yields:
        Tuples of (start_iteration, num_iterations) for each chunk
        
    Example:
        >>> for start, count in chunk_workload(1000, 300):
        ...     print(f"Process {count} iterations starting at {start}")
        Process 300 iterations starting at 0
        Process 300 iterations starting at 300
        Process 300 iterations starting at 600
        Process 100 iterations starting at 900
    """
    for start in range(0, total_iterations, chunk_size):
        remaining = total_iterations - start
        count = min(chunk_size, remaining)
        yield start, count


def aggregate_batch_results(
    batch_results: list[BatchResult],
) -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, int]]:
    """Aggregate results from multiple batches.
    
    Args:
        batch_results: List of BatchResult from different workers
        
    Returns:
        Tuple of (all_durations, all_duration_records, total_criticality_counts)
    """
    # Concatenate all durations
    all_durations = np.concatenate([br.durations for br in batch_results])
    
    # Aggregate duration records by activity
    all_duration_records: dict[str, list[np.ndarray]] = {}
    for batch in batch_results:
        for activity_id, durations in batch.duration_records.items():
            if activity_id not in all_duration_records:
                all_duration_records[activity_id] = []
            all_duration_records[activity_id].append(durations)
    
    # Concatenate duration records for each activity
    merged_duration_records = {
        activity_id: np.concatenate(arrays)
        for activity_id, arrays in all_duration_records.items()
    }
    
    # Sum criticality counts
    total_criticality_counts: dict[str, int] = {}
    for batch in batch_results:
        for activity_id, count in batch.criticality_counts.items():
            total_criticality_counts[activity_id] = (
                total_criticality_counts.get(activity_id, 0) + count
            )
    
    return all_durations, merged_duration_records, total_criticality_counts


def get_optimal_workers() -> int:
    """Determine optimal number of worker processes.
    
    Returns:
        Number of worker processes (defaults to CPU count - 1 or 1 minimum)
    """
    cpu_count = os.cpu_count() or 1
    # Leave one CPU free for the main process and OS
    return max(1, cpu_count - 1)


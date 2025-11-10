"""Simulation results with statistical analysis.

This module provides the SimulationResults class which stores and analyzes
the output of Monte Carlo simulations.
"""

import bisect
from datetime import datetime
from functools import cached_property
from typing import Optional

import numpy as np


class SimulationResults:
    """Immutable results from a Monte Carlo simulation.
    
    This class stores the outcomes of a simulation and provides convenient
    methods and properties for statistical analysis. All expensive calculations
    are lazily evaluated and cached.
    
    Args:
        durations: Array of project durations from all iterations
        duration_records: Dict mapping activity IDs to duration arrays
        criticality_counts: Dict mapping activity IDs to criticality counts
        iterations: Total number of iterations
        schedule_name: Name of the simulated schedule
        timestamp: Simulation timestamp
        seed: Random seed used (if any)
        
    Example:
        >>> results = SimulationResults(
        ...     durations=np.array([45, 48, 52, 50, 47]),
        ...     duration_records={"A1": np.array([10, 11, 12, 11, 10])},
        ...     criticality_counts={"A1": 5},
        ...     iterations=5,
        ...     schedule_name="Test Project"
        ... )
        >>> print(results.mean_duration)
        48.4
    """
    
    def __init__(
        self,
        durations: np.ndarray,
        duration_records: dict[str, np.ndarray],
        criticality_counts: dict[str, int],
        iterations: int,
        schedule_name: str = "Unknown",
        timestamp: Optional[datetime] = None,
        seed: Optional[int] = None,
    ) -> None:
        """Initialize simulation results.
        
        Args:
            durations: Project duration for each iteration
            duration_records: Activity durations for each iteration
            criticality_counts: Count of times each activity was critical
            iterations: Total number of iterations
            schedule_name: Name of the schedule
            timestamp: When simulation was run
            seed: Random seed used
        """
        self._durations = np.array(durations)
        self._duration_records = duration_records
        self._criticality_counts = criticality_counts
        self._iterations = iterations
        self._schedule_name = schedule_name
        self._timestamp = timestamp or datetime.now()
        self._seed = seed
        
        # Sort durations for percentile calculations
        self._sorted_durations = np.sort(self._durations)
    
    @property
    def durations(self) -> np.ndarray:
        """Get array of project durations from all iterations.
        
        Returns:
            NumPy array of durations
        """
        return self._durations.copy()
    
    @property
    def iterations(self) -> int:
        """Get total number of iterations.
        
        Returns:
            Number of iterations
        """
        return self._iterations
    
    @property
    def schedule_name(self) -> str:
        """Get name of simulated schedule.
        
        Returns:
            Schedule name
        """
        return self._schedule_name
    
    @property
    def timestamp(self) -> datetime:
        """Get simulation timestamp.
        
        Returns:
            Timestamp
        """
        return self._timestamp
    
    @property
    def seed(self) -> Optional[int]:
        """Get random seed used.
        
        Returns:
            Seed value or None
        """
        return self._seed
    
    @cached_property
    def mean_duration(self) -> float:
        """Calculate mean project duration.
        
        Returns:
            Mean duration
        """
        return float(np.mean(self._durations))
    
    @cached_property
    def std_deviation(self) -> float:
        """Calculate standard deviation of project duration.
        
        Returns:
            Standard deviation
        """
        return float(np.std(self._durations))
    
    @cached_property
    def min_duration(self) -> float:
        """Get minimum project duration.
        
        Returns:
            Minimum duration
        """
        return float(np.min(self._durations))
    
    @cached_property
    def max_duration(self) -> float:
        """Get maximum project duration.
        
        Returns:
            Maximum duration
        """
        return float(np.max(self._durations))
    
    @cached_property
    def p50(self) -> float:
        """Calculate 50th percentile (median) project duration.
        
        Returns:
            P50 duration
        """
        return self.get_percentile(50)
    
    @cached_property
    def p80(self) -> float:
        """Calculate 80th percentile project duration.
        
        Returns:
            P80 duration
        """
        return self.get_percentile(80)
    
    @cached_property
    def p90(self) -> float:
        """Calculate 90th percentile project duration.
        
        Returns:
            P90 duration
        """
        return self.get_percentile(90)
    
    def get_percentile(self, p: float) -> float:
        """Calculate arbitrary percentile of project duration.
        
        Args:
            p: Percentile to calculate (0-100)
            
        Returns:
            Duration at the specified percentile
        """
        return float(np.percentile(self._durations, p))
    
    def probability_complete_by(self, target_duration: float) -> float:
        """Calculate probability of completing by target duration.
        
        Uses binary search on sorted durations for efficiency.
        
        Args:
            target_duration: Target duration to evaluate
            
        Returns:
            Probability (0-1) of completing by target duration
        """
        # Binary search for insertion point
        idx = bisect.bisect_right(self._sorted_durations, target_duration)
        
        # Probability is fraction of iterations completing before target
        return idx / len(self._sorted_durations)
    
    def get_duration_records(self) -> dict[str, np.ndarray]:
        """Get activity duration records.
        
        Returns:
            Dictionary mapping activity IDs to duration arrays
        """
        return {aid: durations.copy() for aid, durations in self._duration_records.items()}
    
    def get_criticality_counts(self) -> dict[str, int]:
        """Get criticality counts for each activity.
        
        Returns:
            Dictionary mapping activity IDs to criticality counts
        """
        return dict(self._criticality_counts)
    
    def summary(self) -> dict:
        """Get summary statistics as dictionary.
        
        Returns:
            Dictionary with key statistics
        """
        return {
            "schedule_name": self.schedule_name,
            "iterations": self.iterations,
            "mean_duration": self.mean_duration,
            "std_deviation": self.std_deviation,
            "min_duration": self.min_duration,
            "max_duration": self.max_duration,
            "p50": self.p50,
            "p80": self.p80,
            "p90": self.p90,
            "timestamp": self.timestamp.isoformat(),
            "seed": self.seed,
        }
    
    def __repr__(self) -> str:
        """String representation of results.
        
        Returns:
            Formatted string
        """
        return (
            f"SimulationResults("
            f"iterations={self.iterations}, "
            f"mean={self.mean_duration:.2f}, "
            f"p50={self.p50:.2f}, "
            f"p80={self.p80:.2f}, "
            f"p90={self.p90:.2f})"
        )


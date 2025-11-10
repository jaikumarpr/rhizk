"""Vectorized duration sampling for Monte Carlo simulation.

This module provides efficient batch sampling of activity durations
using NumPy vectorized operations for maximum performance.
"""

from typing import Optional

import numpy as np

from ..core.activity import Activity
from ..risk.risk import Risk


class DurationSampler:
    """Efficient vectorized sampler for activity durations and risk events.
    
    This class handles batch sampling of durations using three-point estimation
    and/or explicit risk impacts, utilizing NumPy's vectorized operations for
    optimal performance.
    
    Args:
        seed: Optional random seed for reproducibility
        
    Example:
        >>> sampler = DurationSampler(seed=42)
        >>> activity = Activity(id="A1", name="Test", duration=10,
        ...                     optimistic=8, most_likely=10, pessimistic=15)
        >>> durations = sampler.sample_three_point_batch(activity, size=1000)
        >>> print(f"Mean: {durations.mean():.2f}")
        Mean: 10.99
    """
    
    def __init__(self, seed: Optional[int] = None) -> None:
        """Initialize duration sampler.
        
        Args:
            seed: Optional random seed for reproducibility
        """
        self.rng = np.random.default_rng(seed)
    
    def sample_three_point_batch(
        self,
        activity: Activity,
        size: int,
    ) -> np.ndarray:
        """Sample activity durations using three-point estimation.
        
        Uses triangular distribution with optimistic, most likely,
        and pessimistic estimates.
        
        Args:
            activity: Activity with three-point estimates
            size: Number of samples to generate
            
        Returns:
            Array of sampled durations
        """
        if activity.has_three_point_estimate:
            return self.rng.triangular(
                left=activity.optimistic or activity.duration,
                mode=activity.most_likely or activity.duration,
                right=activity.pessimistic or activity.duration,
                size=size
            )
        else:
            # If no three-point estimate, return constant duration
            return np.full(size, activity.duration)
    
    def sample_risk_events_batch(
        self,
        risks: list[Risk],
        size: int,
    ) -> np.ndarray:
        """Sample risk occurrence events (Bernoulli trials).
        
        For each risk, determine which iterations it occurs based on
        its probability.
        
        Args:
            risks: List of risks to sample
            size: Number of samples to generate
            
        Returns:
            2D array of shape (size, num_risks) with boolean occurrence flags
        """
        if not risks:
            return np.zeros((size, 0), dtype=bool)
        
        # Vectorized Bernoulli sampling for all risks
        probabilities = np.array([risk.probability for risk in risks])
        occurrences = self.rng.random((size, len(risks))) < probabilities
        
        return occurrences
    
    def calculate_risk_impacts_batch(
        self,
        risks: list[Risk],
        base_duration: float,
        occurrences: np.ndarray,
    ) -> np.ndarray:
        """Calculate risk impacts for a batch of iterations.
        
        Args:
            risks: List of risks
            base_duration: Base activity duration
            occurrences: Boolean array of risk occurrences (size, num_risks)
            
        Returns:
            Array of total impacts per iteration
        """
        if not risks or occurrences.size == 0:
            return np.zeros(occurrences.shape[0])
        
        # Calculate impact for each risk
        impacts = np.zeros((occurrences.shape[0], len(risks)))
        
        for idx, risk in enumerate(risks):
            impact_value = risk.calculate_impact(base_duration)
            impacts[:, idx] = impact_value * occurrences[:, idx]
        
        # Sum impacts across all risks
        return impacts.sum(axis=1)


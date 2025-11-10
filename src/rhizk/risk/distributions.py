"""Distribution strategies for sampling durations.

This module provides various probability distribution implementations
for modeling uncertainty in activity durations.
"""

from typing import Protocol, runtime_checkable

import numpy as np

from typing import Optional


@runtime_checkable
class DistributionProtocol(Protocol):
    """Protocol defining the interface for probability distributions.
    
    Distribution implementations sample random values according to
    their underlying probability distribution.
    """
    
    def sample(self, size: int = 1, rng: Optional[np.random.Generator] = None) -> np.ndarray:
        """Sample values from the distribution.
        
        Args:
            size: Number of samples to generate
            rng: Optional random number generator for reproducibility
            
        Returns:
            Array of sampled values
        """
        ...


class TriangularDistribution:
    """Triangular probability distribution for three-point estimation.
    
    The triangular distribution is commonly used in project management
    for modeling uncertainty when you have optimistic, most likely,
    and pessimistic estimates.
    
    Args:
        low: Minimum value (optimistic)
        mode: Most likely value
        high: Maximum value (pessimistic)
        
    Example:
        >>> dist = TriangularDistribution(low=5, mode=10, high=15)
        >>> samples = dist.sample(size=1000)
        >>> print(f"Mean: {samples.mean():.2f}")
        Mean: 10.00
    """
    
    def __init__(self, low: float, mode: float, high: float) -> None:
        """Initialize triangular distribution.
        
        Args:
            low: Minimum value (optimistic)
            mode: Most likely value
            high: Maximum value (pessimistic)
            
        Raises:
            ValueError: If parameters don't satisfy low <= mode <= high
        """
        if not (low <= mode <= high):
            raise ValueError(
                f"Triangular distribution requires low <= mode <= high, "
                f"got low={low}, mode={mode}, high={high}"
            )
        
        self.low = low
        self.mode = mode
        self.high = high
    
    def sample(self, size: int = 1, rng: Optional[np.random.Generator] = None) -> np.ndarray:
        """Sample values from the triangular distribution.
        
        Args:
            size: Number of samples to generate
            rng: Optional random number generator
            
        Returns:
            Array of sampled values
        """
        if rng is None:
            rng = np.random.default_rng()
        
        return rng.triangular(self.low, self.mode, self.high, size=size)


class UniformDistribution:
    """Uniform probability distribution for simple uncertainty.
    
    The uniform distribution assigns equal probability to all values
    in a given range, useful for representing complete uncertainty.
    
    Args:
        low: Minimum value
        high: Maximum value
        
    Example:
        >>> dist = UniformDistribution(low=5, high=15)
        >>> samples = dist.sample(size=1000)
        >>> print(f"Mean: {samples.mean():.2f}")
        Mean: 10.00
    """
    
    def __init__(self, low: float, high: float) -> None:
        """Initialize uniform distribution.
        
        Args:
            low: Minimum value
            high: Maximum value
            
        Raises:
            ValueError: If low >= high
        """
        if low >= high:
            raise ValueError(
                f"Uniform distribution requires low < high, "
                f"got low={low}, high={high}"
            )
        
        self.low = low
        self.high = high
    
    def sample(self, size: int = 1, rng: Optional[np.random.Generator] = None) -> np.ndarray:
        """Sample values from the uniform distribution.
        
        Args:
            size: Number of samples to generate
            rng: Optional random number generator
            
        Returns:
            Array of sampled values
        """
        if rng is None:
            rng = np.random.default_rng()
        
        return rng.uniform(self.low, self.high, size=size)
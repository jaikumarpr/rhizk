"""Base protocols and utilities for analysis modules.

This module defines common interfaces and utilities used across
different analysis implementations.
"""

from typing import Any, Protocol, runtime_checkable

from ..simulation.results import SimulationResults


@runtime_checkable
class AnalyzerProtocol(Protocol):
    """Protocol for analysis implementations.
    
    Analyzers process simulation results to extract insights
    about schedule risk drivers and characteristics.
    """
    
    def analyze(self, results: SimulationResults) -> dict[str, Any]:
        """Analyze simulation results.
        
        Args:
            results: SimulationResults to analyze
            
        Returns:
            Dictionary with analysis results
        """
        ...


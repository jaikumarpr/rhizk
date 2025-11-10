"""Tests for analysis modules."""

import pytest
import numpy as np

from rhizk.simulation.results import SimulationResults
from rhizk.analysis import (
    calculate_sensitivity,
    calculate_criticality,
    calculate_significance
)


class TestAnalysis:
    """Test analysis functions."""
    
    @pytest.fixture
    def sample_results(self):
        """Create sample simulation results for testing."""
        # Create correlated data with fixed random seed for reproducibility
        rng = np.random.RandomState(42)
        base = rng.normal(50, 10, 100)
        
        durations = base.copy()
        duration_records = {
            "A1": base * 0.9 + rng.normal(0, 1, 100),  # Highly correlated (90% of base)
            "A2": base * 0.3 + rng.normal(0, 3, 100),  # Moderately correlated (30% of base)
            "A3": rng.normal(10, 5, 100),  # Not correlated (independent)
        }
        
        criticality_counts = {
            "A1": 80,  # 80% critical
            "A2": 50,  # 50% critical
            "A3": 10,  # 10% critical
        }
        
        return SimulationResults(
            durations=durations,
            duration_records=duration_records,
            criticality_counts=criticality_counts,
            iterations=100,
            schedule_name="Test"
        )
    
    def test_sensitivity_analysis(self, sample_results):
        """Test sensitivity analysis."""
        sensitivity = calculate_sensitivity(sample_results)
        
        assert "A1" in sensitivity
        assert "A2" in sensitivity
        assert "A3" in sensitivity
        
        # A1 should have highest correlation
        assert sensitivity["A1"]["correlation"] > sensitivity["A2"]["correlation"]
        assert sensitivity["A2"]["correlation"] > sensitivity["A3"]["correlation"]
    
    def test_criticality_analysis(self, sample_results):
        """Test criticality analysis."""
        criticality = calculate_criticality(sample_results)
        
        assert "A1" in criticality
        assert criticality["A1"]["criticality"] == 0.8  # 80%
        assert criticality["A2"]["criticality"] == 0.5  # 50%
        assert criticality["A3"]["criticality"] == 0.1  # 10%
    
    def test_significance_analysis(self, sample_results):
        """Test significance analysis."""
        significance = calculate_significance(sample_results)
        
        assert "A1" in significance
        assert "A2" in significance
        assert "A3" in significance
        
        # All should have positive significance
        for activity_id, data in significance.items():
            assert data["significance"] > 0
            assert data["mean_duration"] > 0


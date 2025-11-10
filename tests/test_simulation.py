"""Tests for Monte Carlo simulation."""

import pytest
import numpy as np

from rhizk.core.schedule import Schedule
from rhizk.risk.risk_register import RiskRegister
from rhizk.simulation.simulator import MonteCarloSimulator
from rhizk.simulation.results import SimulationResults


class TestMonteCarloSimulator:
    """Test Monte Carlo simulator."""
    
    def test_simple_simulation(self):
        """Test running a simple simulation."""
        schedule = Schedule(name="Test")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        schedule.add_activity(id="A2", name="Task 2", duration=20)
        schedule.add_dependency("A1", "A2")
        
        simulator = MonteCarloSimulator(schedule=schedule)
        results = simulator.run(iterations=100, seed=42, parallel=False)
        
        assert results.iterations == 100
        assert len(results.durations) == 100
        # With constant durations, all results should be 30
        assert all(d == 30.0 for d in results.durations)
    
    def test_simulation_with_three_point(self):
        """Test simulation with three-point estimation."""
        schedule = Schedule(name="Test")
        schedule.add_activity(
            id="A1",
            name="Task 1",
            duration=10,
            optimistic=8,
            most_likely=10,
            pessimistic=15
        )
        
        simulator = MonteCarloSimulator(schedule=schedule)
        results = simulator.run(iterations=1000, seed=42, parallel=False)
        
        assert results.iterations == 1000
        # Results should vary
        assert results.min_duration < results.mean_duration < results.max_duration
        # Mean should be close to expected value (around 11 for triangular)
        assert 9 < results.mean_duration < 13
    
    def test_simulation_with_risks(self):
        """Test simulation with explicit risks."""
        schedule = Schedule(name="Test")
        schedule.add_activity(id="A1", name="Task 1", duration=10)
        
        risk_register = RiskRegister()
        risk_register.add_risk(
            id="R1",
            name="Test Risk",
            description="Test",
            probability=1.0,  # Always occurs
            impact_days=5.0
        )
        risk_register.link_risk_to_activity("R1", ["A1"])
        
        simulator = MonteCarloSimulator(
            schedule=schedule,
            risk_register=risk_register
        )
        results = simulator.run(iterations=100, seed=42, parallel=False)
        
        # With 100% probability risk, duration should be 10 + 5 = 15
        assert all(abs(d - 15.0) < 0.1 for d in results.durations)
    
    def test_parallel_simulation(self):
        """Test parallel simulation execution."""
        schedule = Schedule(name="Test")
        schedule.add_activity(
            id="A1",
            name="Task 1",
            duration=10,
            optimistic=8,
            most_likely=10,
            pessimistic=15
        )
        
        simulator = MonteCarloSimulator(schedule=schedule)
        
        # Run with parallel enabled
        results_parallel = simulator.run(iterations=1000, seed=42, parallel=True)
        
        # Run serially with same seed
        results_serial = simulator.run(iterations=1000, seed=42, parallel=False)
        
        # Results should be similar (allowing for minor differences due to chunking)
        assert abs(results_parallel.mean_duration - results_serial.mean_duration) < 1.0


class TestSimulationResults:
    """Test SimulationResults class."""
    
    def test_basic_statistics(self):
        """Test basic statistical calculations."""
        durations = np.array([40, 45, 50, 55, 60])
        results = SimulationResults(
            durations=durations,
            duration_records={"A1": durations},
            criticality_counts={"A1": 5},
            iterations=5,
            schedule_name="Test"
        )
        
        assert results.mean_duration == 50.0
        assert results.min_duration == 40.0
        assert results.max_duration == 60.0
        assert results.p50 == 50.0
    
    def test_probability_complete_by(self):
        """Test probability calculation."""
        durations = np.array([40, 50, 60, 70, 80])
        results = SimulationResults(
            durations=durations,
            duration_records={},
            criticality_counts={},
            iterations=5,
            schedule_name="Test"
        )
        
        # 2 out of 5 are <= 50
        assert results.probability_complete_by(50) == 0.4
        
        # All are <= 100
        assert results.probability_complete_by(100) == 1.0
        
        # None are <= 30
        assert results.probability_complete_by(30) == 0.0


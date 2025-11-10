"""Rhizk - Schedule Risk Analysis for Capital Projects.

A Python package for performing Monte Carlo-based Schedule Risk Analysis
on project schedules with support for three-point estimation, explicit
risk registers, and advanced analytics.

Example:
    >>> from rhizk import Schedule, Risk Register, MonteCarloSimulator
    >>> schedule = Schedule(name="Project Alpha")
    >>> schedule.add_activity(id="A1", name="Design", duration=10)
    >>> simulator = MonteCarloSimulator(schedule=schedule)
    >>> results = simulator.run(iterations=1000)
    >>> print(f"P50: {results.p50:.2f} days")
"""

__version__ = "0.1.0"

# Core components
from .core.activity import Activity
from .core.baseline import Baseline
from .core.calendar import CalendarDays, WorkingDays, create_calendar
from .core.constraint import ActivityConstraint, ConstraintType
from .core.dependency import Dependency, DependencyType
from .core.schedule import Schedule

# Risk modeling
from .risk.risk import Risk
from .risk.risk_register import RiskRegister

# Simulation
from .simulation.simulator import MonteCarloSimulator
from .simulation.results import SimulationResults

# Analysis
from .analysis import (
    calculate_sensitivity,
    calculate_criticality,
    calculate_significance,
)

# Visualization (optional dependencies)
try:
    from .visualization import plot_histogram, plot_s_curve, plot_tornado
    _HAS_VIZ = True
except ImportError:
    _HAS_VIZ = False
    plot_histogram = None
    plot_s_curve = None
    plot_tornado = None

# Configuration
from .config import settings

__all__ = [
    # Core
    "Activity",
    "Baseline",
    "CalendarDays",
    "WorkingDays",
    "create_calendar",
    "Schedule",
    "Dependency",
    "DependencyType",
    "ActivityConstraint",
    "ConstraintType",
    # Risk
    "Risk",
    "RiskRegister",
    # Simulation
    "MonteCarloSimulator",
    "SimulationResults",
    # Analysis
    "calculate_sensitivity",
    "calculate_criticality",
    "calculate_significance",
    # Visualization
    "plot_histogram",
    "plot_s_curve",
    "plot_tornado",
    # Configuration
    "settings",
    # Version
    "__version__",
]

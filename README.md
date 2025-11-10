# rhizk - Schedule Risk Analysis for Capital Projects

> Schedule Risk Analysis with Monte Carlo simulation, advanced dependencies, and comprehensive analytics

[![PyPI version](https://img.shields.io/pypi/v/rhizk.svg)](https://pypi.org/project/rhizk/)
[![Python Version](https://img.shields.io/pypi/pyversions/rhizk.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Tests](https://img.shields.io/badge/tests-68%20passing-brightgreen.svg)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen.svg)](tests/)

## 🎯 Key Features

### Core Capabilities
- **🎲 Monte Carlo Simulation**: Parallel execution with process pools for optimal performance
- **📊 Dual Risk Modeling**: Three-point estimation AND explicit risk registers
- **🔗 Advanced Dependencies**: All 4 PDM types (FS, SS, FF, SF) with lags/leads
- **📅 Activity Constraints**: 6 constraint types (SNET, SLAT, FNET, FLAT, MSO, MFO)
- **📌 Milestones**: Zero-duration markers for phase gates and decision points
- **📂 WBS Hierarchy**: Multi-level work breakdown structure with rollup
- **📸 Baseline Management**: Snapshots and variance tracking
- **📈 Comprehensive Analytics**: Sensitivity, criticality, and significance indices

### Technical Excellence
- **⚡ Optimized Performance**: O(V+E) CPM with vectorized NumPy operations
- **🔒 Type-Safe**: Full type hints with immutable data models
- **📅 Flexible Calendars**: Calendar days or working days with holidays
- **💾 Serialization**: Versioned JSON format with backward compatibility
- **🎨 Visualization**: S-curves, histograms, and tornado charts
- **💻 CLI Interface**: Rich command-line interface
- **🧪 Production Quality**: 68 tests, 95% coverage, SOLID principles

## Installation

### Using pip

```bash
# Core functionality
pip install rhizk

# With visualization support
pip install rhizk[viz]

# With CLI support
pip install rhizk[cli]

# With all features
pip install rhizk[all]
```

### Using uv

```bash
# Core functionality
uv add rhizk

# With all features
uv add "rhizk[all]"
```

## Quick Start

### Basic Example

```python
from rhizk import Schedule, MonteCarloSimulator

# Create a schedule
schedule = Schedule(name="Project Alpha")
schedule.add_activity(id="A1", name="Design", duration=10)
schedule.add_activity(id="A2", name="Development", duration=20)
schedule.add_activity(id="A3", name="Testing", duration=15)

# Add dependencies
schedule.add_dependency(predecessor="A1", successor="A2")
schedule.add_dependency(predecessor="A2", successor="A3")

# Run Monte Carlo simulation
simulator = MonteCarloSimulator(schedule=schedule)
results = simulator.run(iterations=10000, seed=42)

# Access results
print(f"Mean duration: {results.mean_duration:.2f} days")
print(f"P50 (median): {results.p50:.2f} days")
print(f"P80: {results.p80:.2f} days")
print(f"P90: {results.p90:.2f} days")
```

### With Three-Point Estimation

```python
from rhizk import Schedule, MonteCarloSimulator

schedule = Schedule(name="Uncertain Project")
schedule.add_activity(
    id="A1",
    name="Design",
    duration=10,
    optimistic=8,
    most_likely=10,
    pessimistic=15
)

simulator = MonteCarloSimulator(schedule=schedule)
results = simulator.run(iterations=10000)

print(f"Mean: {results.mean_duration:.2f} (Baseline: 10)")
```

### With Explicit Risk Register

```python
from rhizk import Schedule, RiskRegister, MonteCarloSimulator

# Create schedule
schedule = Schedule(name="Project with Risks")
schedule.add_activity(id="A1", name="Development", duration=20)

# Create risk register
risks = RiskRegister()
risks.add_risk(
    id="R1",
    name="Resource Unavailability",
    description="Key developer may be unavailable",
    probability=0.3,
    impact_days=5,
    category="Resource"
)
risks.link_risk_to_activity("R1", ["A1"])

# Run simulation with risks
simulator = MonteCarloSimulator(schedule=schedule, risk_register=risks)
results = simulator.run(iterations=10000)

print(f"Without risk: 20 days")
print(f"With risk (mean): {results.mean_duration:.2f} days")
```

## Advanced Features

### Working Days Calendar

```python
from datetime import date
from rhizk import Schedule, WorkingDays, MonteCarloSimulator

# Define holidays
holidays = {date(2025, 1, 1), date(2025, 12, 25)}
calendar = WorkingDays(holidays=holidays)

# Create schedule with working days
schedule = Schedule(name="Business Project", calendar=calendar)
schedule.add_activity(id="A1", name="Task", duration=10)  # 10 working days

simulator = MonteCarloSimulator(schedule=schedule)
results = simulator.run(iterations=1000)
```

### Advanced Analytics

```python
from rhizk.analysis import (
    calculate_sensitivity,
    calculate_criticality,
    calculate_significance
)

# After running simulation
sensitivity = calculate_sensitivity(results)
criticality = calculate_criticality(results)
significance = calculate_significance(results)

# Top 5 schedule drivers by sensitivity
for activity_id, data in list(sensitivity.items())[:5]:
    print(f"{data['name']}: {data['correlation']:.3f}")
```

### Visualization

```python
from rhizk.visualization import plot_histogram, plot_s_curve, plot_tornado

# Generate plots
plot_histogram(results, save_path="histogram.png")
plot_s_curve(results, save_path="s_curve.png")
plot_tornado(results, metric="sensitivity", top_n=10, save_path="tornado.png")
```

### Save and Load

```python
# Save schedule and risks
schedule.save("my_schedule.json")
risks.save("my_risks.json")

# Load later
from rhizk import Schedule, RiskRegister

schedule = Schedule.load("my_schedule.json")
risks = RiskRegister.load("my_risks.json")
```

## CLI Usage

### Analyze Command

```bash
# Basic analysis
rhizk analyze schedule.json --iterations 10000 --output results.json

# With risk register
rhizk analyze schedule.json --risk-register risks.json --iterations 5000

# With custom seed for reproducibility
rhizk analyze schedule.json --iterations 10000 --seed 42
```

### Validate Command

```bash
# Validate schedule for errors
rhizk validate schedule.json
```

## Performance

The new architecture includes advanced parallelization:

- **ProcessPoolExecutor**: Bypasses GIL for CPU-bound simulations
- **Vectorized Operations**: NumPy batch sampling for speed
- **Automatic Chunking**: Optimal work distribution across CPU cores
- **Graceful Fallback**: Automatic switch to serial mode if parallel fails

**Performance Targets**:
- 10k iterations < 5s for 100-activity schedule (8-core CPU)
- Support up to 10k activities with <8GB memory
- Linear scaling with CPU cores (>80% efficiency)


## Development

### Setup with uv

```bash
# Clone the repository
git clone https://github.com/jaikumarpr/rhizk.git
cd rhizk

# Install dependencies with uv
uv sync

# Run tests
uv run pytest
```

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
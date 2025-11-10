# Rhizk Documentation

Welcome to the rhizk documentation!

## 📚 Documentation Structure

- **[Main README](../README.md)** - Quick start guide and feature overview
- **[Examples](../examples/)** - Practical examples for each feature
- **[Contributing](../CONTRIBUTING.md)** - Development guidelines
- **[Changelog](../CHANGELOG.md)** - Version history and release notes

## 📖 Quick Links

### Getting Started
- [Installation](../README.md#installation)
- [Quick Start](../README.md#quick-start)
- [Basic Example](../examples/example_01_milestones.py)

### Core Concepts
- **Schedule**: The main container for your project
- **Activity**: Individual tasks with durations and dependencies
- **Dependency**: Relationships between activities (FS, SS, FF, SF)
- **Constraint**: Date-based restrictions (SNET, SLAT, FNET, FLAT, MSO, MFO)
- **Milestone**: Zero-duration markers for phase gates
- **WBS**: Hierarchical work breakdown structure
- **Baseline**: Immutable snapshot for variance tracking

### Advanced Topics
- **Monte Carlo Simulation**: Running probabilistic analysis
- **Risk Modeling**: Three-point estimation and risk registers
- **Analytics**: Sensitivity, criticality, and significance indices
- **Parallelization**: Optimizing simulation performance

## 🎓 Learning Path

1. **Beginner**: Start with [example_01_milestones.py](../examples/example_01_milestones.py)
2. **Intermediate**: Work through examples 02-05
3. **Advanced**: Study [tier1_complete_example.py](../examples/tier1_complete_example.py)
4. **Expert**: Read the source code and tests

## 🔧 API Reference

### Core Classes

```python
from rhizk import (
    Schedule,           # Main schedule container
    Activity,           # Task definition
    Dependency,         # Activity relationships
    DependencyType,     # FS, SS, FF, SF
    ActivityConstraint, # Date constraints
    ConstraintType,     # SNET, SLAT, etc.
    Baseline,           # Schedule snapshot
    Risk,               # Risk definition
    RiskRegister,       # Risk collection
    MonteCarloSimulator,# Simulation engine
    SimulationResults,  # Simulation output
)
```

### Key Methods

#### Schedule
- `add_activity()` - Add a task
- `add_dependency()` - Link tasks
- `validate()` - Check for errors
- `get_critical_path()` - Find critical activities
- `set_baseline()` - Create snapshot
- `calculate_variance_to_baseline()` - Track changes

#### MonteCarloSimulator
- `run()` - Execute simulation
- Results include: mean, p10, p50, p80, p90, std_deviation

#### Analytics
- `calculate_sensitivity()` - Correlation analysis
- `calculate_criticality()` - Critical path frequency
- `calculate_significance()` - Time consumption ratio

## 🧪 Testing

Run the test suite:

```bash
pytest tests/
```

See [tests/](../tests/) for comprehensive examples.

## 📝 Data Formats

See [examples/data/](../examples/data/) for JSON format specifications.

## 🐛 Troubleshooting

### Common Issues

**Import errors**:
```bash
pip install -e .
```

**Circular dependencies**:
Check your dependency graph - schedules must be acyclic (DAG).

**Constraint conflicts**:
Ensure constraint dates are compatible with dependencies.

**Slow simulations**:
- Reduce iteration count
- Simplify schedule
- Use ProcessPoolExecutor (automatic)

## 🤝 Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for development guidelines.

## 📄 License

MIT License - see [LICENSE](../LICENSE) for details.

---

**For detailed examples, see the [examples/](../examples/) directory.**


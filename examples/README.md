# Rhizk Examples

This directory contains practical examples demonstrating rhizk's features.

## 📁 Structure

```
examples/
├── README.md                          # This file
├── data/                              # Example data files
│   ├── example_schedule.json         # Basic schedule example
│   ├── example_risks.json            # Risk register example
│   └── tier1_example_schedule.json   # Advanced features example
│
├── complete_example.py                # Original comprehensive example
│
├── example_01_milestones.py          # Milestones (phase gates)
├── example_02_advanced_dependencies.py # All 4 dependency types + lags
├── example_03_constraints.py          # All 6 constraint types
├── example_04_baseline_management.py  # Baseline & variance tracking
├── example_05_wbs_hierarchy.py        # WBS structure & rollup
├── example_06_simple_integration.py   # All features together
│
└── tier1_complete_example.py          # Complete Tier 1 demonstration
```

## 🚀 Quick Start

### Run Any Example

```bash
# From project root
cd /path/to/rhizk

# Run with PYTHONPATH
PYTHONPATH=src python examples/example_01_milestones.py

# Or install package first
pip install -e .
python examples/example_01_milestones.py
```

## 📖 Example Descriptions

### Individual Feature Examples

#### 1️⃣ **example_01_milestones.py**
**Focus**: Milestones (zero-duration markers)

Learn how to:
- Create milestones with `is_milestone=True`
- Classify milestones with `milestone_type`
- Include milestones in critical path analysis

**Project**: Software Release v2.0 (6 activities, 3 milestones)

#### 2️⃣ **example_02_advanced_dependencies.py**
**Focus**: All 4 dependency types with lags

Learn how to:
- Use FS, SS, FF, SF dependencies
- Apply lags (delays) and leads (fast-tracking)
- Model parallel work and synchronized completion

**Project**: Building Construction (5 activities)

#### 3️⃣ **example_03_constraints.py**
**Focus**: All 6 constraint types

Learn how to:
- Apply SNET, SLAT, FNET, FLAT constraints
- Use hard constraints (MSO, MFO)
- Handle date-driven dependencies

**Project**: Constrained Project (7 activities with various constraints)

#### 4️⃣ **example_04_baseline_management.py**
**Focus**: Baseline snapshots and variance tracking

Learn how to:
- Create baseline snapshots
- Calculate variances (duration, start, finish)
- Track project changes over time

**Project**: Website Redesign (5 activities, with changes)

#### 5️⃣ **example_05_wbs_hierarchy.py**
**Focus**: Work Breakdown Structure

Learn how to:
- Create multi-level WBS hierarchies
- Use summary tasks with rollup
- Query and navigate WBS structure

**Project**: ERP Implementation (14 activities, 5 summary tasks)

#### 6️⃣ **example_06_simple_integration.py**
**Focus**: All features working together

A realistic marketing campaign demonstrating:
- WBS hierarchy (3 phases)
- Milestones (3 decision points)
- Advanced dependencies (SS, FF with lags)
- Constraints (SNET, MFO)
- Baseline management

**Project**: Marketing Campaign Launch (11 activities)

### Complete Examples

#### 🎯 **tier1_complete_example.py**
**Focus**: Comprehensive demonstration

A full-scale software development project showing:
- All dependency types
- All constraint types
- Milestones
- WBS hierarchy
- Baseline management
- 1000-iteration Monte Carlo simulation
- Advanced analytics

**Project**: Software Development (9 activities, 2 milestones)

#### 📦 **complete_example.py**
**Focus**: Original comprehensive example

End-to-end workflow including:
- Schedule creation
- Risk register
- Simulation
- Analytics
- Visualization
- Save/load

## 💡 Learning Path

### Beginner
Start with individual features in order:
1. Milestones → 2. Dependencies → 3. Constraints → 4. Baseline → 5. WBS → 6. Integration

### Intermediate
Jump to specific examples based on your needs:
- Need to track project phases? → Example 1 (Milestones)
- Need to model parallel work? → Example 2 (Dependencies)
- Have date-driven constraints? → Example 3 (Constraints)
- Need to track changes? → Example 4 (Baseline)

### Advanced
Study the complete examples:
- `tier1_complete_example.py` - See everything working together
- `complete_example.py` - Original comprehensive workflow

## 📊 Example Output

Each example includes:
- ✅ Clear console output with section headers
- ✅ Step-by-step demonstrations
- ✅ Explanatory comments
- ✅ Schedule analysis results
- ✅ Simulation statistics
- ✅ Best practices summary

## 🛠️ Modifying Examples

Feel free to modify examples:

1. **Change durations**: Adjust optimistic/most likely/pessimistic
2. **Add activities**: Expand projects with more tasks
3. **Modify dependencies**: Try different types and lags
4. **Add constraints**: Experiment with different dates
5. **Increase iterations**: Run more simulations

## 📚 Data Files

The `data/` directory contains JSON examples:

- **example_schedule.json**: Basic schedule structure
- **example_risks.json**: Risk register format
- **tier1_example_schedule.json**: Advanced features

These can be loaded with:
```python
from rhizk.utils.serialization import load_json

schedule_data = load_json("examples/data/example_schedule.json")
```

## 🐛 Troubleshooting

### Import Errors
```bash
# Solution 1: Install package
pip install -e .

# Solution 2: Set PYTHONPATH
export PYTHONPATH=src:$PYTHONPATH
python examples/example_01_milestones.py
```

### Slow Simulation
Reduce iterations:
```python
# Change from
results = simulator.run(iterations=10000)

# To
results = simulator.run(iterations=100)
```

## 📝 Tips

1. **Start small**: Begin with example 1
2. **Experiment**: Modify values to see effects
3. **Read output**: Each example explains what it's doing
4. **Check tests**: See `tests/` for more usage patterns

---

**For more information**, see the main [README.md](../README.md) in the project root.


# Contributing to Rhizk

Thank you for your interest in contributing to Rhizk! This document provides guidelines and instructions for contributing.

## Code of Conduct

Be respectful, inclusive, and professional in all interactions.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
- Minimal code example if possible

### Suggesting Features

Feature requests are welcome! Please create an issue describing:
- The problem you're trying to solve
- Your proposed solution
- Why this would be useful to others

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clean, readable code
   - Follow existing code style
   - Add type hints
   - Write docstrings for public APIs

4. **Add tests**
   - All new features must have tests
   - Aim for >80% code coverage
   - Run the test suite:
     ```bash
     pytest tests/
     ```

5. **Update documentation**
   - Update README.md if needed
   - Add docstrings to new functions/classes
   - Update CHANGELOG.md

6. **Commit your changes**
   ```bash
   git commit -m "feat: add your feature description"
   ```
   Use conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`

7. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Development Setup

### Using UV (Recommended)

```bash
# Clone the repository
git clone https://github.com/jaikumarpr/rhizk.git
cd rhizk

# Install dependencies
uv sync

# Run tests
uv run pytest tests/

# Run specific test file
uv run pytest tests/test_core.py -v
```

### Using pip

```bash
# Clone the repository
git clone https://github.com/jaikumarpr/rhizk.git
cd rhizk

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in development mode
pip install -e ".[all]"

# Install dev dependencies
pip install pytest pytest-cov mypy ruff
```

## Code Style

### Python Style Guide

- Follow PEP 8
- Use type hints for all function signatures
- Maximum line length: 100 characters
- Use descriptive variable names

### Code Quality Tools

```bash
# Format code
ruff format src/rhizk

# Lint code
ruff check src/rhizk

# Type check
mypy src/rhizk
```

### Example Code Style

```python
def calculate_total_duration(
    activities: Mapping[str, Activity],
    calendar: CalendarProtocol,
) -> float:
    """Calculate total project duration.
    
    Args:
        activities: Mapping of activity IDs to Activity objects
        calendar: Calendar implementation for date calculations
        
    Returns:
        Total project duration in days
        
    Raises:
        ValidationError: If activities contain circular dependencies
        
    Example:
        >>> activities = {"A1": Activity(...)}
        >>> duration = calculate_total_duration(activities, CalendarDays())
        >>> print(f"Duration: {duration:.1f} days")
    """
    # Implementation
    pass
```

## Testing Guidelines

### Test Structure

```
tests/
├── test_core.py              # Core models
├── test_dependencies.py      # Dependencies & constraints
├── test_risk.py              # Risk management
├── test_simulation.py        # Monte Carlo
├── test_analysis.py          # Analytics
└── test_integration.py       # Integration tests
```

### Writing Tests

```python
import pytest
from rhizk import Schedule, Activity

class TestSchedule:
    """Test Schedule class."""
    
    def test_add_activity(self):
        """Test adding an activity to schedule."""
        schedule = Schedule(name="Test")
        schedule.add_activity(id="A1", name="Task", duration=10)
        
        assert len(schedule.get_all_activities()) == 1
        activity = schedule.get_activity("A1")
        assert activity.duration == 10
    
    def test_invalid_duration_raises_error(self):
        """Test that negative duration raises ValidationError."""
        schedule = Schedule(name="Test")
        
        with pytest.raises(ValidationError):
            schedule.add_activity(id="A1", name="Task", duration=-5)
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src/rhizk --cov-report=html

# Run specific test
pytest tests/test_core.py::TestSchedule::test_add_activity -v

# Run in parallel
pytest tests/ -n auto
```

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def function_name(param1: str, param2: int) -> bool:
    """Short description (one line).
    
    Longer description if needed, explaining behavior,
    edge cases, and important details.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When param2 is negative
        
    Example:
        >>> result = function_name("test", 5)
        >>> print(result)
        True
    """
```

### Adding Examples

When adding new features, include an example in `examples/`:

```python
"""Example: Your Feature Name

Demonstrates how to use your new feature.
"""

from rhizk import Schedule

def main():
    print("=" * 70)
    print("Example: Your Feature")
    print("=" * 70)
    
    # Your example code
    schedule = Schedule(name="Example")
    
    # Explain what's happening
    print("Results...")

if __name__ == "__main__":
    main()
```

## Project Structure

```
rhizk/
├── src/rhizk/              # Source code
│   ├── core/               # Core models
│   ├── risk/               # Risk modeling
│   ├── simulation/         # Monte Carlo
│   ├── analysis/           # Analytics
│   ├── visualization/      # Plotting
│   └── utils/              # Utilities
├── tests/                  # Test suite
├── examples/               # Example scripts
├── docs/                   # Documentation
├── README.md               # Main documentation
├── CHANGELOG.md            # Version history
├── CONTRIBUTING.md         # This file
└── pyproject.toml          # Project configuration
```

## Release Process

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md` with all changes
3. Update `src/rhizk/__init__.py` version
4. Create git tag: `git tag v1.2.0`
5. Push tag: `git push origin v1.2.0`
6. GitHub Actions will build and publish to PyPI

## Getting Help

- Create an issue for bugs or questions
- Check existing issues first
- Be patient and respectful

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Rhizk!** 🎉


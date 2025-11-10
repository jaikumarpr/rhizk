# Example Data Files

This directory contains JSON example files demonstrating rhizk's data formats.

## Files

### 📄 `example_schedule.json`
**Basic schedule with v1.0 format**

Contains:
- Simple activities with durations
- Basic dependencies (predecessor strings)
- Three-point estimation
- Traditional format

Use case: Learning the basic schedule structure

### 📄 `example_risks.json`
**Risk register example**

Contains:
- Risk definitions with probability and impact
- Activity linkages
- Absolute and relative impacts

Use case: Understanding risk modeling

### 📄 `tier1_example_schedule.json`
**Advanced schedule with v1.1 format**

Contains:
- Milestones
- Advanced dependencies (FS, SS, FF, SF) with lags
- Activity constraints (SNET, SLAT, etc.)
- WBS hierarchy
- Summary tasks

Use case: Exploring Tier 1 features

## Loading Data

```python
from rhizk.utils.serialization import load_json

# Load schedule
schedule_data = load_json("examples/data/example_schedule.json")

# Load risk register
risk_data = load_json("examples/data/example_risks.json")
```

## JSON Format

### Schedule Format (v1.1)

```json
{
  "name": "Project Name",
  "activities": [
    {
      "id": "A1",
      "name": "Activity Name",
      "duration": 10.0,
      "optimistic": 8.0,
      "most_likely": 10.0,
      "pessimistic": 15.0,
      "is_milestone": false,
      "milestone_type": null,
      "predecessors": [
        {
          "predecessor_id": "A0",
          "type": "FS",
          "lag": 0.0
        }
      ],
      "wbs_code": "1.1",
      "parent_wbs": "1",
      "is_summary": false,
      "constraint": {
        "type": "SNET",
        "date": "2025-03-01"
      }
    }
  ]
}
```

### Risk Register Format

```json
{
  "risks": [
    {
      "id": "R1",
      "name": "Risk Name",
      "description": "Risk description",
      "probability": 0.3,
      "absolute_impact": 5.0,
      "relative_impact": 0.2,
      "affected_activities": ["A1", "A2"]
    }
  ]
}
```

## Creating Your Own

To export your schedule:

```python
from rhizk import Schedule
from rhizk.utils.serialization import save_json

schedule = Schedule(name="My Project")
# ... add activities ...

save_json(schedule.to_dict(), "my_schedule.json")
```

---

**See parent directory** [examples/README.md](../README.md) for usage examples.


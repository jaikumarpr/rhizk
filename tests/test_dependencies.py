"""Tests for Dependency and Constraint models.

Tests all dependency types (FS, SS, FF, SF) with lags/leads,
and all constraint types (SNET, SLAT, FNET, FLAT, MSO, MFO).
"""

import pytest
from datetime import date, datetime

from rhizk.core.activity import Activity
from rhizk.core.dependency import Dependency, DependencyType
from rhizk.core.constraint import ActivityConstraint, ConstraintType
from rhizk.core.baseline import Baseline


class TestDependencyModel:
    """Test Dependency and DependencyType models."""
    
    def test_dependency_creation(self):
        """Test creating a dependency with type and lag."""
        dep = Dependency("A1", DependencyType.FS, 0.0)
        assert dep.predecessor_id == "A1"
        assert dep.dependency_type == DependencyType.FS
        assert dep.lag == 0.0
    
    def test_dependency_with_lag(self):
        """Test dependency with positive and negative lag."""
        # Positive lag (delay)
        dep = Dependency("A1", DependencyType.FS, 2.0)
        assert dep.lag == 2.0
        
        # Negative lag (lead)
        dep_lead = Dependency("A2", DependencyType.FS, -3.0)
        assert dep_lead.lag == -3.0
    
    def test_dependency_types(self):
        """Test all four dependency types."""
        assert DependencyType.FS.value == "FS"
        assert DependencyType.SS.value == "SS"
        assert DependencyType.FF.value == "FF"
        assert DependencyType.SF.value == "SF"
    
    def test_dependency_serialization(self):
        """Test dependency to_dict and from_dict."""
        dep = Dependency("A1", DependencyType.SS, 1.5)
        data = dep.to_dict()
        
        assert data["predecessor_id"] == "A1"
        assert data["type"] == "SS"
        assert data["lag"] == 1.5
        
        # Reconstruct
        dep2 = Dependency.from_dict(data)
        assert dep2.predecessor_id == dep.predecessor_id
        assert dep2.dependency_type == dep.dependency_type
        assert dep2.lag == dep.lag


class TestConstraintModel:
    """Test ActivityConstraint and ConstraintType models."""
    
    def test_constraint_creation(self):
        """Test creating a constraint."""
        constraint = ActivityConstraint(
            ConstraintType.SNET,
            date(2025, 3, 1)
        )
        assert constraint.constraint_type == ConstraintType.SNET
        assert constraint.constraint_date == date(2025, 3, 1)
    
    def test_constraint_applies_to_start(self):
        """Test start constraint detection."""
        snet = ActivityConstraint(ConstraintType.SNET, date(2025, 3, 1))
        assert snet.applies_to_start() is True
        assert snet.applies_to_finish() is False
        
        slat = ActivityConstraint(ConstraintType.SLAT, date(2025, 3, 1))
        assert slat.applies_to_start() is True
        
        mso = ActivityConstraint(ConstraintType.MSO, date(2025, 3, 1))
        assert mso.applies_to_start() is True
    
    def test_constraint_applies_to_finish(self):
        """Test finish constraint detection."""
        fnet = ActivityConstraint(ConstraintType.FNET, date(2025, 6, 30))
        assert fnet.applies_to_finish() is True
        assert fnet.applies_to_start() is False
        
        flat = ActivityConstraint(ConstraintType.FLAT, date(2025, 6, 30))
        assert flat.applies_to_finish() is True
        
        mfo = ActivityConstraint(ConstraintType.MFO, date(2025, 6, 30))
        assert mfo.applies_to_finish() is True
    
    def test_hard_constraints(self):
        """Test hard constraint detection."""
        mso = ActivityConstraint(ConstraintType.MSO, date(2025, 3, 1))
        assert mso.is_hard_constraint() is True
        
        mfo = ActivityConstraint(ConstraintType.MFO, date(2025, 6, 30))
        assert mfo.is_hard_constraint() is True
        
        snet = ActivityConstraint(ConstraintType.SNET, date(2025, 3, 1))
        assert snet.is_hard_constraint() is False
    
    def test_constraint_serialization(self):
        """Test constraint to_dict and from_dict."""
        constraint = ActivityConstraint(ConstraintType.FNET, date(2025, 4, 15))
        data = constraint.to_dict()
        
        assert data["type"] == "FNET"
        assert data["date"] == "2025-04-15"
        
        # Reconstruct
        constraint2 = ActivityConstraint.from_dict(data)
        assert constraint2.constraint_type == constraint.constraint_type
        assert constraint2.constraint_date == constraint.constraint_date


class TestUpdatedActivity:
    """Test Activity model with v1.1 features."""
    
    def test_milestone_creation(self):
        """Test creating a milestone activity."""
        milestone = Activity(
            id="M1",
            name="Design Complete",
            duration=0.0,
            is_milestone=True,
            milestone_type="Phase Gate"
        )
        assert milestone.is_milestone is True
        assert milestone.milestone_type == "Phase Gate"
        assert milestone.duration == 0.0
    
    def test_milestone_validation(self):
        """Test that milestones must have zero duration."""
        with pytest.raises(Exception):  # ValidationError
            Activity(
                id="M1",
                name="Bad Milestone",
                duration=5.0,
                is_milestone=True
            )
    
    def test_wbs_hierarchy(self):
        """Test WBS fields on activity."""
        activity = Activity(
            id="A1",
            name="Design Work",
            duration=10.0,
            parent_wbs="1.2",
            wbs_code="1.2.3"
        )
        assert activity.parent_wbs == "1.2"
        assert activity.wbs_code == "1.2.3"
    
    def test_summary_task(self):
        """Test summary task creation."""
        summary = Activity(
            id="S1",
            name="Design Phase",
            duration=0.0,
            is_summary=True,
            wbs_code="1.2"
        )
        assert summary.is_summary is True
        assert summary.duration == 0.0
    
    def test_activity_with_constraint(self):
        """Test activity with date constraint."""
        constraint = ActivityConstraint(ConstraintType.SNET, date(2025, 3, 1))
        activity = Activity(
            id="A1",
            name="Foundation Work",
            duration=5.0,
            constraint=constraint
        )
        assert activity.constraint is not None
        assert activity.constraint.constraint_type == ConstraintType.SNET
    
    def test_activity_with_dependencies(self):
        """Test activity with Dependency objects."""
        deps = [
            Dependency("A1", DependencyType.FS, 0.0),
            Dependency("A2", DependencyType.SS, 2.0)
        ]
        activity = Activity(
            id="A3",
            name="Build",
            duration=10.0,
            predecessors=deps
        )
        assert len(activity.predecessors) == 2
        assert activity.predecessors[0].dependency_type == DependencyType.FS
        assert activity.predecessors[1].lag == 2.0
    
    def test_get_predecessor_ids_backward_compat(self):
        """Test backward compatible ID extraction."""
        deps = [
            Dependency("A1", DependencyType.FS, 0.0),
            Dependency("A2", DependencyType.SS, 1.0)
        ]
        activity = Activity(
            id="A3",
            name="Build",
            duration=10.0,
            predecessors=deps
        )
        pred_ids = activity.get_predecessor_ids()
        assert pred_ids == ["A1", "A2"]
    
    def test_activity_serialization_v11(self):
        """Test activity serialization with v1.1 fields."""
        constraint = ActivityConstraint(ConstraintType.FNET, date(2025, 5, 1))
        activity = Activity(
            id="A1",
            name="Test Activity",
            duration=10.0,
            is_milestone=False,
            parent_wbs="1.2",
            wbs_code="1.2.3",
            constraint=constraint,
            predecessors=[Dependency("A0", DependencyType.FS, 0.0)]
        )
        
        data = activity.to_dict()
        
        # Verify new fields are serialized
        assert data["is_milestone"] is False
        assert data["parent_wbs"] == "1.2"
        assert data["wbs_code"] == "1.2.3"
        assert data["constraint"] is not None
        assert data["constraint"]["type"] == "FNET"
        assert len(data["predecessors"]) == 1
        assert data["predecessors"][0]["type"] == "FS"
    
    def test_activity_deserialization_v11(self):
        """Test activity deserialization with v1.1 format."""
        data = {
            "id": "A1",
            "name": "Test Activity",
            "duration": 10.0,
            "is_milestone": False,  # Regular activity, not a milestone
            "parent_wbs": "1.2",
            "wbs_code": "1.2.3",
            "constraint": {
                "type": "SNET",
                "date": "2025-03-01"
            },
            "predecessors": [
                {"predecessor_id": "A0", "type": "FS", "lag": 0.0}
            ],
            "successors": []
        }
        
        activity = Activity.from_dict(data)
        
        assert activity.id == "A1"
        assert activity.is_milestone is False
        assert activity.parent_wbs == "1.2"
        assert activity.wbs_code == "1.2.3"
        assert activity.constraint is not None
        assert activity.constraint.constraint_type == ConstraintType.SNET
        assert len(activity.predecessors) == 1
    
    def test_activity_backward_compatibility_v10(self):
        """Test that v1.0 format (string predecessors) still works."""
        data = {
            "id": "A2",
            "name": "Old Format Activity",
            "duration": 8.0,
            "predecessors": ["A1"],  # Old format: strings instead of objects
            "successors": []
        }
        
        activity = Activity.from_dict(data)
        
        assert activity.id == "A2"
        assert len(activity.predecessors) == 1
        assert activity.predecessors[0].predecessor_id == "A1"
        assert activity.predecessors[0].dependency_type == DependencyType.FS
        assert activity.predecessors[0].lag == 0.0
        # New fields should have defaults
        assert activity.is_milestone is False
        assert activity.parent_wbs is None
        assert activity.constraint is None


class TestBaselineModel:
    """Test Baseline model."""
    
    def test_baseline_creation(self):
        """Test creating a baseline."""
        activities = {
            "A1": Activity(id="A1", name="Task 1", duration=5.0),
            "A2": Activity(id="A2", name="Task 2", duration=10.0)
        }
        
        baseline = Baseline(
            name="Approved Baseline",
            timestamp=datetime.now(),
            activities=activities,
            total_duration=15.0
        )
        
        assert baseline.name == "Approved Baseline"
        assert len(baseline.activities) == 2
        assert baseline.total_duration == 15.0
    
    def test_baseline_calculate_variance(self):
        """Test variance calculation."""
        baseline_activity = Activity(
            id="A1",
            name="Task 1",
            duration=5.0,
            early_start=0.0,
            early_finish=5.0
        )
        
        baseline = Baseline(
            name="Baseline",
            timestamp=datetime.now(),
            activities={"A1": baseline_activity},
            total_duration=5.0
        )
        
        # Current activity with changes
        current_activity = Activity(
            id="A1",
            name="Task 1",
            duration=7.0,  # 2 days longer
            early_start=1.0,  # Started 1 day later
            early_finish=8.0  # Finished 3 days later
        )
        
        variance = baseline.calculate_variance(current_activity)
        
        assert variance["duration_variance"] == 2.0
        assert variance["start_variance"] == 1.0
        assert variance["finish_variance"] == 3.0
    
    def test_baseline_get_activity(self):
        """Test retrieving activity from baseline."""
        activity = Activity(id="A1", name="Task 1", duration=5.0)
        baseline = Baseline(
            name="Baseline",
            timestamp=datetime.now(),
            activities={"A1": activity},
            total_duration=5.0
        )
        
        retrieved = baseline.get_activity("A1")
        assert retrieved is not None
        assert retrieved.id == "A1"
        
        not_found = baseline.get_activity("A99")
        assert not_found is None
    
    def test_baseline_serialization(self):
        """Test baseline to_dict and from_dict."""
        activities = {
            "A1": Activity(id="A1", name="Task 1", duration=5.0)
        }
        
        baseline = Baseline(
            name="Test Baseline",
            timestamp=datetime(2025, 3, 1, 10, 30, 0),
            activities=activities,
            total_duration=5.0
        )
        
        data = baseline.to_dict()
        
        assert data["name"] == "Test Baseline"
        assert data["total_duration"] == 5.0
        assert len(data["activities"]) == 1
        
        # Reconstruct
        baseline2 = Baseline.from_dict(data)
        assert baseline2.name == baseline.name
        assert baseline2.total_duration == baseline.total_duration
        assert len(baseline2.activities) == len(baseline.activities)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


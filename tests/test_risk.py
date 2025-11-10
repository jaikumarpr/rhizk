"""Tests for risk modeling."""

import pytest

from rhizk.risk.risk import Risk
from rhizk.risk.risk_register import RiskRegister
from rhizk.utils.exceptions import ValidationError


class TestRisk:
    """Test Risk model."""
    
    def test_risk_with_absolute_impact(self):
        """Test creating risk with absolute impact."""
        risk = Risk(
            id="R1",
            name="Test Risk",
            description="Test description",
            probability=0.3,
            impact_days=5.0
        )
        assert risk.id == "R1"
        assert risk.probability == 0.3
        assert risk.has_absolute_impact
        assert not risk.has_relative_impact
        assert risk.calculate_impact(10.0) == 5.0
    
    def test_risk_with_relative_impact(self):
        """Test creating risk with relative impact."""
        risk = Risk(
            id="R1",
            name="Test Risk",
            description="Test",
            probability=0.5,
            impact_percent=0.2
        )
        assert risk.has_relative_impact
        assert not risk.has_absolute_impact
        assert risk.calculate_impact(10.0) == 2.0  # 20% of 10
    
    def test_risk_without_impact(self):
        """Test that risk must have either impact type."""
        with pytest.raises(ValidationError):
            Risk(
                id="R1",
                name="Test",
                description="Test",
                probability=0.5
            )
    
    def test_risk_with_both_impacts(self):
        """Test that risk cannot have both impact types."""
        with pytest.raises(ValidationError):
            Risk(
                id="R1",
                name="Test",
                description="Test",
                probability=0.5,
                impact_days=5.0,
                impact_percent=0.2
            )
    
    def test_invalid_probability(self):
        """Test that probability must be 0-1."""
        with pytest.raises(ValidationError):
            Risk(
                id="R1",
                name="Test",
                description="Test",
                probability=1.5,  # Invalid
                impact_days=5.0
            )


class TestRiskRegister:
    """Test RiskRegister model."""
    
    def test_add_and_get_risk(self):
        """Test adding and retrieving risks."""
        register = RiskRegister()
        register.add_risk(
            id="R1",
            name="Test Risk",
            description="Test",
            probability=0.3,
            impact_days=5.0
        )
        
        risk = register.get_risk("R1")
        assert risk.id == "R1"
        assert risk.name == "Test Risk"
    
    def test_link_risk_to_activity(self):
        """Test linking risks to activities."""
        register = RiskRegister()
        register.add_risk(
            id="R1",
            name="Test",
            description="Test",
            probability=0.3,
            impact_days=5.0
        )
        
        register.link_risk_to_activity("R1", ["A1", "A2"])
        
        risks_for_a1 = register.get_risks_for_activity("A1")
        assert len(risks_for_a1) == 1
        assert risks_for_a1[0].id == "R1"
        
        activities = register.get_activities_for_risk("R1")
        assert "A1" in activities
        assert "A2" in activities
    
    def test_save_and_load(self, tmp_path):
        """Test saving and loading risk register."""
        register = RiskRegister()
        register.add_risk(
            id="R1",
            name="Test Risk",
            description="Test",
            probability=0.3,
            impact_days=5.0
        )
        register.link_risk_to_activity("R1", ["A1"])
        
        # Save
        file_path = tmp_path / "risks.json"
        register.save(file_path)
        
        # Load
        loaded = RiskRegister.load(file_path)
        risk = loaded.get_risk("R1")
        assert risk.name == "Test Risk"
        assert len(loaded.get_risks_for_activity("A1")) == 1


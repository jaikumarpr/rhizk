"""Risk model for schedule risk analysis.

This module defines the Risk dataclass representing a single risk
that can impact one or more activities in a schedule.
"""

from dataclasses import dataclass
from typing import Optional

from ..utils.exceptions import ValidationError
from ..utils.validation import validate_non_empty_string, validate_probability


@dataclass(frozen=True)
class Risk:
    """Represents a risk that can impact project schedule activities.
    
    A risk has a probability of occurrence and an impact on activity duration,
    which can be specified as either absolute days or a percentage increase.
    
    Args:
        id: Unique risk identifier
        name: Risk name
        description: Detailed risk description
        probability: Probability of occurrence (0.0 to 1.0)
        impact_days: Impact as absolute days (mutually exclusive with impact_percent)
        impact_percent: Impact as percentage increase (mutually exclusive with impact_days)
        category: Optional risk category
        owner: Optional risk owner
        
    Example:
        >>> risk = Risk(
        ...     id="R1",
        ...     name="Resource Unavailability",
        ...     description="Key developer may be unavailable",
        ...     probability=0.3,
        ...     impact_days=5,
        ...     category="Resource"
        ... )
        >>> print(risk.has_absolute_impact)
        True
    """
    
    id: str
    name: str
    description: str
    probability: float
    impact_days: Optional[float] = None
    impact_percent: Optional[float] = None
    category: Optional[str] = None
    owner: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Validate risk data after initialization."""
        # Validate required fields
        validate_non_empty_string(self.id, "Risk ID")
        validate_non_empty_string(self.name, "Risk name")
        validate_probability(self.probability, "Risk probability")
        
        # Validate that exactly one impact type is specified
        has_days = self.impact_days is not None
        has_percent = self.impact_percent is not None
        
        if not (has_days or has_percent):
            raise ValidationError(
                "Risk must specify either impact_days or impact_percent",
                {"id": self.id}
            )
        
        if has_days and has_percent:
            raise ValidationError(
                "Risk cannot specify both impact_days and impact_percent",
                {
                    "id": self.id,
                    "impact_days": self.impact_days,
                    "impact_percent": self.impact_percent,
                }
            )
        
        # Validate impact values
        if has_days and self.impact_days is not None and self.impact_days <= 0:
            raise ValidationError(
                "impact_days must be positive",
                {"id": self.id, "impact_days": self.impact_days}
            )
        
        if has_percent and self.impact_percent is not None:
            if self.impact_percent <= 0:
                raise ValidationError(
                    "impact_percent must be positive",
                    {"id": self.id, "impact_percent": self.impact_percent}
                )
    
    @property
    def has_absolute_impact(self) -> bool:
        """Check if risk has absolute impact (days).
        
        Returns:
            True if risk specifies impact_days
        """
        return self.impact_days is not None
    
    @property
    def has_relative_impact(self) -> bool:
        """Check if risk has relative impact (percentage).
        
        Returns:
            True if risk specifies impact_percent
        """
        return self.impact_percent is not None
    
    def calculate_impact(self, base_duration: float) -> float:
        """Calculate the impact on a given activity duration.
        
        Args:
            base_duration: Base activity duration
            
        Returns:
            Additional duration to add if risk occurs
        """
        if self.has_absolute_impact:
            return self.impact_days or 0.0
        else:
            return base_duration * (self.impact_percent or 0.0)
    
    def to_dict(self) -> dict:
        """Convert risk to dictionary for serialization.
        
        Returns:
            Dictionary representation
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "probability": self.probability,
            "impact_days": self.impact_days,
            "impact_percent": self.impact_percent,
            "category": self.category,
            "owner": self.owner,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Risk":
        """Create Risk from dictionary.
        
        Args:
            data: Dictionary with risk data
            
        Returns:
            Risk instance
        """
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            probability=data["probability"],
            impact_days=data.get("impact_days"),
            impact_percent=data.get("impact_percent"),
            category=data.get("category"),
            owner=data.get("owner"),
        )


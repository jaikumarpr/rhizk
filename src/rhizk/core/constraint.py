"""Constraint models for schedule date restrictions.

This module defines constraint types and the ActivityConstraint dataclass for
representing date-based restrictions on activities.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum


class ConstraintType(Enum):
    """Types of date constraints that can be applied to activities.
    
    Attributes:
        SNET: Start No Earlier Than - Activity cannot start before date
        SLAT: Start No Later Than - Activity must start by date
        FNET: Finish No Earlier Than - Activity cannot finish before date
        FLAT: Finish No Later Than - Activity must finish by date
        MSO: Must Start On - Activity must start exactly on date
        MFO: Must Finish On - Activity must finish exactly on date
    """
    SNET = "SNET"  # Start No Earlier Than
    SLAT = "SLAT"  # Start No Later Than
    FNET = "FNET"  # Finish No Earlier Than
    FLAT = "FLAT"  # Finish No Later Than
    MSO = "MSO"    # Must Start On (exact date)
    MFO = "MFO"    # Must Finish On (exact date)


@dataclass(frozen=True)
class ActivityConstraint:
    """Represents a date constraint on an activity.
    
    Constraints override normal CPM scheduling logic to enforce specific
    date restrictions, such as permit dates, equipment availability, or
    contractual deadlines.
    
    Args:
        constraint_type: Type of constraint (SNET, SLAT, FNET, FLAT, MSO, MFO)
        constraint_date: The date the constraint applies to
        
    Example:
        >>> from datetime import date
        >>> # Activity cannot start before March 1st
        >>> constraint = ActivityConstraint(
        ...     ConstraintType.SNET,
        ...     date(2025, 3, 1)
        ... )
        >>> 
        >>> # Activity must finish exactly on June 30th
        >>> constraint = ActivityConstraint(
        ...     ConstraintType.MFO,
        ...     date(2025, 6, 30)
        ... )
    """
    
    constraint_type: ConstraintType
    constraint_date: date
    
    def applies_to_start(self) -> bool:
        """Check if constraint applies to activity start date.
        
        Returns:
            True if constraint affects start date (SNET, SLAT, MSO)
        """
        return self.constraint_type in (
            ConstraintType.SNET,
            ConstraintType.SLAT,
            ConstraintType.MSO
        )
    
    def applies_to_finish(self) -> bool:
        """Check if constraint applies to activity finish date.
        
        Returns:
            True if constraint affects finish date (FNET, FLAT, MFO)
        """
        return self.constraint_type in (
            ConstraintType.FNET,
            ConstraintType.FLAT,
            ConstraintType.MFO
        )
    
    def is_hard_constraint(self) -> bool:
        """Check if this is a hard constraint (exact date required).
        
        Returns:
            True if constraint is MSO or MFO (exact date required)
        """
        return self.constraint_type in (ConstraintType.MSO, ConstraintType.MFO)
    
    def to_dict(self) -> dict:
        """Convert constraint to dictionary for serialization.
        
        Returns:
            Dictionary with type and date
        """
        return {
            "type": self.constraint_type.value,
            "date": self.constraint_date.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ActivityConstraint":
        """Create ActivityConstraint from dictionary.
        
        Args:
            data: Dictionary with type and date fields
            
        Returns:
            ActivityConstraint instance
        """
        return cls(
            constraint_type=ConstraintType[data["type"]],
            constraint_date=date.fromisoformat(data["date"])
        )
    
    def __str__(self) -> str:
        """String representation of constraint.
        
        Returns:
            Human-readable string
        """
        return f"{self.constraint_type.value} {self.constraint_date.isoformat()}"

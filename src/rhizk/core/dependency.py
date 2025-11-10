"""Dependency models for schedule relationships.

This module defines dependency types and the Dependency dataclass for
representing relationships between activities with type and lag support.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from ..utils.logging import get_logger

logger = get_logger(__name__)


class DependencyType(Enum):
    """Types of schedule dependencies between activities.
    
    Attributes:
        FS: Finish-to-Start - Predecessor must finish before successor starts
        SS: Start-to-Start - Both activities must start together (or with lag)
        FF: Finish-to-Finish - Both activities must finish together (or with lag)
        SF: Start-to-Finish - Predecessor starts before successor finishes (rare)
    """
    FS = "FS"  # Finish-to-Start (most common)
    SS = "SS"  # Start-to-Start
    FF = "FF"  # Finish-to-Finish
    SF = "SF"  # Start-to-Finish (rare, used for just-in-time scheduling)


@dataclass(frozen=True)
class Dependency:
    """Represents a dependency relationship between two activities.
    
    A dependency defines how one activity (predecessor) relates to another
    activity (successor), including the type of relationship and any time
    offset (lag or lead).
    
    Args:
        predecessor_id: ID of the predecessor activity
        dependency_type: Type of dependency (FS, SS, FF, SF)
        lag: Time offset in days (positive=delay/lag, negative=lead)
        
    Example:
        >>> # Finish-to-Start with 5-day lag
        >>> dep = Dependency("A1", DependencyType.FS, 5.0)
        >>> 
        >>> # Start-to-Start with 3-day lead (fast-track)
        >>> dep = Dependency("A2", DependencyType.SS, -3.0)
    """
    
    predecessor_id: str
    dependency_type: DependencyType = DependencyType.FS
    lag: float = 0.0
    
    def __post_init__(self) -> None:
        """Validate dependency data and log warnings for unusual patterns."""
        # Log warning for SF dependencies with large positive lags (unusual pattern)
        if self.dependency_type == DependencyType.SF and self.lag > 10:
            logger.warning(
                f"SF dependency with large positive lag ({self.lag} days) is unusual. "
                f"Predecessor {self.predecessor_id} - verify this is intentional."
            )
        
        # Log warning for very large negative lags (leads)
        if self.lag < -30:
            logger.warning(
                f"Very large lead time ({abs(self.lag)} days) detected for "
                f"predecessor {self.predecessor_id}. Verify this is intentional."
            )
    
    def to_dict(self) -> dict:
        """Convert dependency to dictionary for serialization.
        
        Returns:
            Dictionary with predecessor_id, type, and lag
        """
        return {
            "predecessor_id": self.predecessor_id,
            "type": self.dependency_type.value,
            "lag": self.lag
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Dependency":
        """Create Dependency from dictionary.
        
        Supports both "predecessor_id" (v1.1) and "id" (legacy) keys.
        
        Args:
            data: Dictionary with predecessor_id/id, type, and lag fields
            
        Returns:
            Dependency instance
        """
        # Support both "predecessor_id" and "id" for backward compatibility
        predecessor_id = data.get("predecessor_id") or data.get("id")
        if not predecessor_id:
            raise ValueError("Dependency data must contain 'predecessor_id' or 'id'")
        
        return cls(
            predecessor_id=predecessor_id,
            dependency_type=DependencyType[data["type"]],
            lag=data.get("lag", 0.0)
        )
    
    def __str__(self) -> str:
        """String representation of dependency.
        
        Returns:
            Human-readable string
        """
        lag_str = ""
        if self.lag != 0:
            if self.lag > 0:
                lag_str = f" +{self.lag}d"
            else:
                lag_str = f" {self.lag}d"
        
        return f"{self.predecessor_id} --{self.dependency_type.value}{lag_str}-->"


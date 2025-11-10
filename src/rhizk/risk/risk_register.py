"""Risk register for managing project risks.

This module implements the RiskRegister class, which manages a collection
of risks and their relationships to schedule activities.
"""

from collections import defaultdict
from pathlib import Path
from threading import RLock
from typing import Optional, Union

from .risk import Risk
from ..utils.exceptions import ValidationError
from ..utils.serialization import load_json, save_json
from ..utils.validation import validate_unique_id, validate_id_exists


class RiskRegister:
    """Manages a collection of risks and their links to activities.
    
    The RiskRegister provides CRUD operations for risks and maintains
    the mapping between risks and the activities they affect. It is
    thread-safe for concurrent access.
    
    Example:
        >>> register = RiskRegister()
        >>> register.add_risk(
        ...     id="R1",
        ...     name="Resource Unavailability",
        ...     description="Key developer may be unavailable",
        ...     probability=0.3,
        ...     impact_days=5
        ... )
        >>> register.link_risk_to_activity("R1", ["A1", "A2"])
        >>> risks = register.get_risks_for_activity("A1")
        >>> print(len(risks))
        1
    """
    
    def __init__(self) -> None:
        """Initialize an empty risk register."""
        self._risks: dict[str, Risk] = {}
        self._activity_risks: dict[str, list[str]] = defaultdict(list)
        self._lock = RLock()  # For thread-safe operations
    
    def add_risk(
        self,
        id: str,
        name: str,
        description: str = "",
        probability: float = 0.5,
        impact_days: Optional[float] = None,
        impact_percent: Optional[float] = None,
        category: Optional[str] = None,
        owner: Optional[str] = None,
    ) -> None:
        """Add a new risk to the register.
        
        Args:
            id: Unique risk identifier
            name: Risk name
            description: Risk description
            probability: Probability of occurrence (0-1)
            impact_days: Impact as absolute days
            impact_percent: Impact as percentage increase
            category: Optional risk category
            owner: Optional risk owner
            
        Raises:
            ValidationError: If risk ID is not unique
        """
        with self._lock:
            validate_unique_id(id, set(self._risks.keys()), "Risk ID")
            
            risk = Risk(
                id=id,
                name=name,
                description=description,
                probability=probability,
                impact_days=impact_days,
                impact_percent=impact_percent,
                category=category,
                owner=owner,
            )
            
            self._risks[id] = risk
    
    def update_risk(
        self,
        id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        probability: Optional[float] = None,
        impact_days: Optional[float] = None,
        impact_percent: Optional[float] = None,
        category: Optional[str] = None,
        owner: Optional[str] = None,
    ) -> None:
        """Update an existing risk.
        
        Args:
            id: Risk ID to update
            name: New name (if provided)
            description: New description (if provided)
            probability: New probability (if provided)
            impact_days: New impact days (if provided)
            impact_percent: New impact percent (if provided)
            category: New category (if provided)
            owner: New owner (if provided)
            
        Raises:
            ValidationError: If risk not found
        """
        with self._lock:
            validate_id_exists(id, set(self._risks.keys()), "Risk")
            
            existing = self._risks[id]
            
            # Create updated risk with new values or existing ones
            updated_risk = Risk(
                id=id,
                name=name or existing.name,
                description=description if description is not None else existing.description,
                probability=probability if probability is not None else existing.probability,
                impact_days=impact_days if impact_days is not None else existing.impact_days,
                impact_percent=impact_percent if impact_percent is not None else existing.impact_percent,
                category=category if category is not None else existing.category,
                owner=owner if owner is not None else existing.owner,
            )
            
            self._risks[id] = updated_risk
    
    def delete_risk(self, id: str) -> None:
        """Delete a risk from the register.
        
        Args:
            id: Risk ID to delete
            
        Raises:
            ValidationError: If risk not found
        """
        with self._lock:
            validate_id_exists(id, set(self._risks.keys()), "Risk")
            
            # Remove risk
            del self._risks[id]
            
            # Remove all activity links
            for activity_id in list(self._activity_risks.keys()):
                if id in self._activity_risks[activity_id]:
                    self._activity_risks[activity_id].remove(id)
                    if not self._activity_risks[activity_id]:
                        del self._activity_risks[activity_id]
    
    def get_risk(self, id: str) -> Risk:
        """Get a risk by ID.
        
        Args:
            id: Risk ID
            
        Returns:
            Risk instance
            
        Raises:
            ValidationError: If risk not found
        """
        with self._lock:
            validate_id_exists(id, set(self._risks.keys()), "Risk")
            return self._risks[id]
    
    def get_all_risks(self) -> dict[str, Risk]:
        """Get all risks in the register.
        
        Returns:
            Dictionary mapping risk IDs to Risk instances
        """
        with self._lock:
            return dict(self._risks)
    
    def link_risk_to_activity(
        self,
        risk_id: str,
        activity_ids: Union[str, list[str]],
    ) -> None:
        """Link a risk to one or more activities.
        
        Args:
            risk_id: Risk ID
            activity_ids: Single activity ID or list of activity IDs
            
        Raises:
            ValidationError: If risk not found
            
        Note:
            This method does not validate that activity IDs exist in the schedule.
            Validation happens during simulation when the schedule is available.
        """
        with self._lock:
            validate_id_exists(risk_id, set(self._risks.keys()), "Risk")
            
            # Normalize to list
            if isinstance(activity_ids, str):
                activity_ids = [activity_ids]
            
            # Add links
            for activity_id in activity_ids:
                if risk_id not in self._activity_risks[activity_id]:
                    self._activity_risks[activity_id].append(risk_id)
    
    def unlink_risk_from_activity(
        self,
        risk_id: str,
        activity_id: str,
    ) -> None:
        """Remove link between a risk and an activity.
        
        Args:
            risk_id: Risk ID
            activity_id: Activity ID
        """
        with self._lock:
            if activity_id in self._activity_risks:
                if risk_id in self._activity_risks[activity_id]:
                    self._activity_risks[activity_id].remove(risk_id)
                    if not self._activity_risks[activity_id]:
                        del self._activity_risks[activity_id]
    
    def get_risks_for_activity(self, activity_id: str) -> list[Risk]:
        """Get all risks affecting a specific activity.
        
        Args:
            activity_id: Activity ID
            
        Returns:
            List of Risk instances affecting the activity
        """
        with self._lock:
            risk_ids = self._activity_risks.get(activity_id, [])
            return [self._risks[rid] for rid in risk_ids]
    
    def get_activities_for_risk(self, risk_id: str) -> list[str]:
        """Get all activities affected by a specific risk.
        
        Args:
            risk_id: Risk ID
            
        Returns:
            List of activity IDs
            
        Raises:
            ValidationError: If risk not found
        """
        with self._lock:
            validate_id_exists(risk_id, set(self._risks.keys()), "Risk")
            
            return [
                activity_id
                for activity_id, risk_ids in self._activity_risks.items()
                if risk_id in risk_ids
            ]
    
    def save(self, file_path: Union[str, Path]) -> None:
        """Save risk register to JSON file.
        
        Args:
            file_path: Path to output file
        """
        with self._lock:
            data = {
                "risks": [risk.to_dict() for risk in self._risks.values()],
                "activity_links": dict(self._activity_risks),
            }
            save_json(data, file_path)
    
    @classmethod
    def load(cls, file_path: Union[str, Path]) -> "RiskRegister":
        """Load risk register from JSON file.
        
        Args:
            file_path: Path to input file
            
        Returns:
            RiskRegister instance
        """
        data = load_json(file_path)
        
        register = cls()
        
        # Load risks
        for risk_data in data["risks"]:
            risk = Risk.from_dict(risk_data)
            register._risks[risk.id] = risk
        
        # Load activity links
        register._activity_risks = defaultdict(
            list,
            {k: list(v) for k, v in data.get("activity_links", {}).items()}
        )
        
        return register


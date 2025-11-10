"""Validation utilities for rhizk package.

This module provides reusable validation functions for common data types
and business logic constraints.
"""

from typing import Any

from .exceptions import ValidationError


def validate_positive(value: float, name: str) -> None:
    """Validate that a value is positive.
    
    Args:
        value: Value to validate
        name: Name of the value (for error messages)
        
    Raises:
        ValidationError: If value is not positive
    """
    if value <= 0:
        raise ValidationError(
            f"{name} must be positive",
            {"value": value, "name": name}
        )


def validate_probability(value: float, name: str) -> None:
    """Validate that a value is a valid probability (0-1).
    
    Args:
        value: Value to validate
        name: Name of the value (for error messages)
        
    Raises:
        ValidationError: If value is not between 0 and 1
    """
    if not 0 <= value <= 1:
        raise ValidationError(
            f"{name} must be between 0 and 1",
            {"value": value, "name": name}
        )


def validate_non_empty_string(value: str, name: str) -> None:
    """Validate that a string is not empty.
    
    Args:
        value: String to validate
        name: Name of the value (for error messages)
        
    Raises:
        ValidationError: If string is empty
    """
    if not value or not value.strip():
        raise ValidationError(
            f"{name} must not be empty",
            {"name": name}
        )


def validate_unique_id(value: str, existing_ids: set[str], name: str = "ID") -> None:
    """Validate that an ID is unique.
    
    Args:
        value: ID to validate
        existing_ids: Set of existing IDs
        name: Name of the ID field (for error messages)
        
    Raises:
        ValidationError: If ID already exists
    """
    if value in existing_ids:
        raise ValidationError(
            f"{name} must be unique",
            {"id": value, "name": name}
        )


def validate_id_exists(value: str, existing_ids: set[str], name: str = "ID") -> None:
    """Validate that an ID exists in a collection.
    
    Args:
        value: ID to validate
        existing_ids: Set of valid IDs
        name: Name of the ID field (for error messages)
        
    Raises:
        ValidationError: If ID does not exist
    """
    if value not in existing_ids:
        raise ValidationError(
            f"{name} not found",
            {"id": value, "name": name, "valid_ids": list(existing_ids)[:10]}
        )


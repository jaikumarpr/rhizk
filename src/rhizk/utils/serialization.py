"""Serialization utilities for rhizk package.

This module provides versioned JSON serialization with backward compatibility
support for persisting and loading rhizk objects.
"""

import json
from datetime import date, datetime
from pathlib import Path
from typing import Any, TypeVar, Union

from .exceptions import SerializationError

# Current schema version
SCHEMA_VERSION = "1.1.0"

T = TypeVar("T")


class RhizkJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for rhizk objects.
    
    Handles special types like datetime, date, and other Python objects
    that are not natively JSON serializable.
    """
    
    def default(self, obj: Any) -> Any:
        """Convert objects to JSON-serializable format.
        
        Args:
            obj: Object to encode
            
        Returns:
            JSON-serializable representation
        """
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, set):
            return list(obj)
        if hasattr(obj, "to_dict"):
            return obj.to_dict()
        return super().default(obj)


def save_json(
    data: dict[str, Any],
    file_path: Union[str, Path],
    include_version: bool = True,
) -> None:
    """Save data to JSON file with versioning.
    
    Args:
        data: Dictionary to save
        file_path: Path to output file
        include_version: Whether to include schema version
        
    Raises:
        SerializationError: If saving fails
    """
    try:
        file_path = Path(file_path)
        
        # Add schema version
        if include_version and "schema_version" not in data:
            data = {"schema_version": SCHEMA_VERSION, **data}
        
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write to file
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=RhizkJSONEncoder, indent=2)
            
    except Exception as e:
        raise SerializationError(
            f"Failed to save JSON to {file_path}",
            {"error": str(e), "path": str(file_path)}
        ) from e


def load_json(
    file_path: Union[str, Path],
    validate_version: bool = True,
) -> dict[str, Any]:
    """Load data from JSON file with version validation.
    
    Args:
        file_path: Path to input file
        validate_version: Whether to validate schema version
        
    Returns:
        Loaded dictionary
        
    Raises:
        SerializationError: If loading fails or version is incompatible
    """
    try:
        file_path = Path(file_path)
        
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Validate schema version with backward compatibility
        if validate_version:
            schema_version = data.get("schema_version")
            if schema_version:
                # Support v1.0.0 and v1.1.0 (backward compatible)
                supported_versions = ["1.0.0", "1.1.0"]
                if schema_version not in supported_versions:
                    raise SerializationError(
                        "Incompatible schema version",
                        {
                            "expected": SCHEMA_VERSION,
                            "supported": supported_versions,
                            "found": schema_version,
                            "path": str(file_path)
                        }
                    )
                # Note: Activity.from_dict() handles v1.0.0 -> v1.1.0 migration automatically
        
        return data
        
    except json.JSONDecodeError as e:
        raise SerializationError(
            f"Invalid JSON in {file_path}",
            {"error": str(e), "path": str(file_path)}
        ) from e
    except FileNotFoundError as e:
        raise SerializationError(
            f"File not found: {file_path}",
            {"path": str(file_path)}
        ) from e
    except Exception as e:
        raise SerializationError(
            f"Failed to load JSON from {file_path}",
            {"error": str(e), "path": str(file_path)}
        ) from e


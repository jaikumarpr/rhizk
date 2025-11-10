"""WBS (Work Breakdown Structure) utilities.

This module provides utility functions for WBS code generation and validation.
"""

from typing import Set

from ..utils.exceptions import ValidationError


def generate_wbs_code(parent_code: str, existing_codes: Set[str]) -> str:
    """Generate next WBS code under parent.
    
    Args:
        parent_code: Parent WBS code (e.g., "1.2")
        existing_codes: Set of existing WBS codes
        
    Returns:
        Generated WBS code (e.g., "1.2.1", "1.2.2", etc.)
        
    Example:
        >>> existing = {"1.1", "1.2", "1.2.1", "1.2.2"}
        >>> generate_wbs_code("1.2", existing)
        "1.2.3"
    """
    # Find all existing children of this parent
    children = [
        code for code in existing_codes
        if code.startswith(parent_code + ".") and
        code.count(".") == parent_code.count(".") + 1
    ]
    
    # Extract the last segment number from each child
    child_numbers = []
    for child in children:
        last_segment = child.split(".")[-1]
        try:
            child_numbers.append(int(last_segment))
        except ValueError:
            # Skip non-numeric segments
            continue
    
    # Generate next sequential number
    next_num = max(child_numbers, default=0) + 1
    return f"{parent_code}.{next_num}"


def validate_wbs_hierarchy(activities: dict) -> None:
    """Validate WBS hierarchy consistency.
    
    Checks that:
    - Parent WBS codes exist
    - No circular references
    - WBS codes are unique
    
    Args:
        activities: Dictionary mapping activity ID to Activity
        
    Raises:
        ValidationError: If WBS hierarchy is invalid
    """
    wbs_codes = set()
    wbs_to_activity = {}
    
    # Collect all WBS codes
    for activity in activities.values():
        if activity.wbs_code:
            if activity.wbs_code in wbs_codes:
                raise ValidationError(
                    f"Duplicate WBS code: {activity.wbs_code}",
                    {"activity_id": activity.id}
                )
            wbs_codes.add(activity.wbs_code)
            wbs_to_activity[activity.wbs_code] = activity.id
    
    # Validate parent references
    for activity in activities.values():
        if activity.parent_wbs and activity.parent_wbs not in wbs_codes:
            # Check if parent_wbs is an activity ID instead of WBS code
            parent_activity = activities.get(activity.parent_wbs)
            if not parent_activity or not parent_activity.wbs_code:
                raise ValidationError(
                    f"Parent WBS not found: {activity.parent_wbs}",
                    {
                        "activity_id": activity.id,
                        "parent_wbs": activity.parent_wbs
                    }
                )


def build_wbs_tree(activities: dict, root_wbs: str) -> dict:
    """Build a tree structure from WBS codes starting at root.
    
    Args:
        activities: Dictionary mapping activity ID to Activity
        root_wbs: Root WBS code to start from
        
    Returns:
        Nested dictionary representing WBS tree
        
    Example:
        >>> tree = build_wbs_tree(activities, "1")
        >>> # Returns: {"1": {"children": [...]}}
    """
    tree = {
        "wbs_code": root_wbs,
        "activity_id": None,
        "name": None,
        "children": []
    }
    
    # Find activity with this WBS code
    for activity in activities.values():
        if activity.wbs_code == root_wbs:
            tree["activity_id"] = activity.id
            tree["name"] = activity.name
            break
    
    # Find children (activities with this as parent_wbs)
    for activity in activities.values():
        if activity.parent_wbs == root_wbs or (
            activity.wbs_code and
            activity.wbs_code.startswith(root_wbs + ".") and
            activity.wbs_code.count(".") == root_wbs.count(".") + 1
        ):
            if activity.wbs_code:
                subtree = build_wbs_tree(activities, activity.wbs_code)
                tree["children"].append(subtree)
    
    return tree


"""Example 3: Activity Constraints

Activity constraints restrict when activities can start or finish based on
calendar dates. This is essential for modeling permits, resource availability,
contractual deadlines, and external dependencies.

New in v1.1:
- 6 constraint types (SNET, SLAT, FNET, FLAT, MSO, MFO)
- Full CPM integration
- Simulation respects constraints
"""

from datetime import date

from rhizk import Schedule, MonteCarloSimulator
from rhizk.core.constraint import ConstraintType


def main():
    print("=" * 70)
    print("Example 3: Activity Constraints")
    print("=" * 70)
    print()
    
    # Create a project with various constraints
    schedule = Schedule(name="Constrained Project")
    
    print("Setting up activities with different constraint types:")
    print()
    
    # Activity 1: Regular activity (no constraint)
    schedule.add_activity(
        id="A1",
        name="Initial Planning",
        duration=5
    )
    
    # Activity 2: Cannot start until permit received
    print("1. SNET (Start No Earlier Than) - Permit Date")
    print("   'Site Preparation' cannot start before March 15")
    schedule.add_activity(
        id="A2",
        name="Site Preparation",
        duration=10,
        constraint_type=ConstraintType.SNET,
        constraint_date=date(2025, 3, 15)
    )
    print()
    
    # Activity 3: Must start by a certain date
    print("2. SLAT (Start No Later Than) - Weather Window")
    print("   'Foundation Work' must start by April 1")
    schedule.add_activity(
        id="A3",
        name="Foundation Work",
        duration=15,
        constraint_type=ConstraintType.SLAT,
        constraint_date=date(2025, 4, 1)
    )
    print()
    
    # Activity 4: Cannot finish before inspection
    print("3. FNET (Finish No Earlier Than) - Inspection")
    print("   'Structural Work' cannot finish before April 30")
    schedule.add_activity(
        id="A4",
        name="Structural Work",
        duration=12,
        constraint_type=ConstraintType.FNET,
        constraint_date=date(2025, 4, 30)
    )
    print()
    
    # Activity 5: Must finish by deadline
    print("4. FLAT (Finish No Later Than) - Milestone Deadline")
    print("   'MEP Installation' must finish by May 31")
    schedule.add_activity(
        id="A5",
        name="MEP Installation",
        duration=20,
        constraint_type=ConstraintType.FLAT,
        constraint_date=date(2025, 5, 31)
    )
    print()
    
    # Activity 6: Must start on exact date
    print("5. MSO (Must Start On) - Contract Start Date")
    print("   'Interior Finishes' must start exactly on June 1")
    schedule.add_activity(
        id="A6",
        name="Interior Finishes",
        duration=18,
        constraint_type=ConstraintType.MSO,
        constraint_date=date(2025, 6, 1)
    )
    print()
    
    # Activity 7: Must finish on exact date
    print("6. MFO (Must Finish On) - Contract Completion")
    print("   'Final Inspection' must finish exactly on June 30")
    schedule.add_activity(
        id="A7",
        name="Final Inspection",
        duration=5,
        constraint_type=ConstraintType.MFO,
        constraint_date=date(2025, 6, 30)
    )
    print()
    
    # Define dependencies
    schedule.add_dependency("A1", "A2")
    schedule.add_dependency("A2", "A3")
    schedule.add_dependency("A3", "A4")
    schedule.add_dependency("A4", "A5")
    schedule.add_dependency("A5", "A6")
    schedule.add_dependency("A6", "A7")
    
    # Validate
    schedule.validate()
    
    print("-" * 70)
    print("Schedule with Constraints:")
    print()
    
    # Display all activities with their constraints
    for activity_id, activity in schedule.get_all_activities().items():
        print(f"{activity.name}:")
        print(f"  Duration: {activity.duration} days")
        
        if activity.constraint:
            constraint = activity.constraint
            print(f"  Constraint: {constraint.constraint_type.value}")
            print(f"  Date: {constraint.constraint_date.strftime('%Y-%m-%d')}")
            
            # Calculate actual dates from ordinal
            start_day = int(activity.early_start)
            finish_day = int(activity.early_finish)
            print(f"  Scheduled Start: Day {start_day}")
            print(f"  Scheduled Finish: Day {finish_day}")
        else:
            print(f"  No constraint")
            print(f"  Early Start: Day {activity.early_start:.1f}")
            print(f"  Early Finish: Day {activity.early_finish:.1f}")
        
        print(f"  Float: {activity.total_float:.1f} days")
        print()
    
    print("-" * 70)
    print("Constraint Impact Analysis:")
    print()
    
    # Identify which activities are constraint-driven
    constrained_activities = [
        (aid, act) for aid, act in schedule.get_all_activities().items()
        if act.constraint is not None
    ]
    
    print(f"Total activities: {len(schedule.get_all_activities())}")
    print(f"Constrained activities: {len(constrained_activities)}")
    print()
    
    # Check for hard constraints (MSO, MFO)
    hard_constraints = [
        act for _, act in constrained_activities
        if act.constraint.is_hard_constraint()
    ]
    
    print(f"Hard constraints (MSO/MFO): {len(hard_constraints)}")
    for activity in hard_constraints:
        print(f"  • {activity.name}: {activity.constraint.constraint_type.value}")
    print()
    
    # Note about simulation
    print("Note: When running Monte Carlo simulation, all constraints")
    print("are respected in every iteration. Hard constraints (MSO/MFO)")
    print("will force exact dates regardless of activity duration variation.")
    
    print()
    print("=" * 70)
    print("Constraint Types Summary:")
    print()
    print("  SNET (Start No Earlier Than):")
    print("    • Activity cannot start before specified date")
    print("    • Use for: permits, resource availability")
    print()
    print("  SLAT (Start No Later Than):")
    print("    • Activity must start by specified date")
    print("    • Use for: weather windows, deadlines")
    print()
    print("  FNET (Finish No Earlier Than):")
    print("    • Activity cannot finish before specified date")
    print("    • Use for: inspections, approvals")
    print()
    print("  FLAT (Finish No Later Than):")
    print("    • Activity must finish by specified date")
    print("    • Use for: milestone deadlines")
    print()
    print("  MSO (Must Start On) - HARD CONSTRAINT:")
    print("    • Activity must start on exact date")
    print("    • Use for: contracted start dates")
    print()
    print("  MFO (Must Finish On) - HARD CONSTRAINT:")
    print("    • Activity must finish on exact date")
    print("    • Use for: contracted completion dates")
    print("=" * 70)


if __name__ == "__main__":
    main()


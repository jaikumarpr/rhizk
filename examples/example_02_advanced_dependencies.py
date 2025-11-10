"""Example 2: Advanced Dependency Types with Lags

This example demonstrates all 4 dependency types (FS, SS, FF, SF) and 
how to use lags (delays) and leads (fast-tracking) to model complex
project relationships.

New in v1.1:
- DependencyType enum (FS, SS, FF, SF)
- Lag parameter (positive = delay, negative = lead)
- Full CPM integration
"""

from rhizk import Schedule, MonteCarloSimulator
from rhizk.core.dependency import DependencyType


def main():
    print("=" * 70)
    print("Example 2: Advanced Dependency Types & Lags")
    print("=" * 70)
    print()
    
    # Create a construction project schedule
    schedule = Schedule(name="Building Construction")
    
    # Activity 1: Foundation
    schedule.add_activity(
        id="A1",
        name="Pour Foundation",
        duration=10,
        optimistic=9,
        most_likely=10,
        pessimistic=12
    )
    
    # Activity 2: Framing (starts after foundation)
    schedule.add_activity(
        id="A2",
        name="Framing",
        duration=15,
        optimistic=13,
        most_likely=15,
        pessimistic=18
    )
    
    # Activity 3: Electrical (can start with framing)
    schedule.add_activity(
        id="A3",
        name="Electrical Rough-In",
        duration=8,
        optimistic=7,
        most_likely=8,
        pessimistic=10
    )
    
    # Activity 4: Plumbing (can start with framing)
    schedule.add_activity(
        id="A4",
        name="Plumbing Rough-In",
        duration=7,
        optimistic=6,
        most_likely=7,
        pessimistic=9
    )
    
    # Activity 5: Drywall (waits for MEP)
    schedule.add_activity(
        id="A5",
        name="Drywall Installation",
        duration=12,
        optimistic=10,
        most_likely=12,
        pessimistic=15
    )
    
    print("Dependency Types Demonstrated:")
    print()
    
    # 1. Finish-to-Start (FS) - Traditional Sequential
    print("1. FS (Finish-to-Start) with 3-day curing lag:")
    print("   Foundation must finish before framing starts")
    print("   + 3 days for concrete curing")
    schedule.add_dependency("A1", "A2", DependencyType.FS, lag=3.0)
    print()
    
    # 2. Start-to-Start (SS) - Parallel Start
    print("2. SS (Start-to-Start) with 2-day lag:")
    print("   Electrical starts 2 days after framing starts")
    print("   (Allows parallel work once framing is underway)")
    schedule.add_dependency("A2", "A3", DependencyType.SS, lag=2.0)
    print()
    
    # 3. Start-to-Start for plumbing too
    print("3. SS (Start-to-Start) with 3-day lag:")
    print("   Plumbing starts 3 days after framing starts")
    schedule.add_dependency("A2", "A4", DependencyType.SS, lag=3.0)
    print()
    
    # 4. Finish-to-Finish (FF) - Synchronized Completion
    print("4. FF (Finish-to-Finish) with -1 day lead:")
    print("   Electrical finishes 1 day BEFORE framing")
    print("   (Fast-tracking: electrical crew finishes early)")
    schedule.add_dependency("A2", "A3", DependencyType.FF, lag=-1.0)
    print()
    
    # 5. Drywall waits for both electrical and plumbing
    print("5. FS dependencies for drywall:")
    print("   Drywall starts after electrical AND plumbing finish")
    schedule.add_dependency("A3", "A5", DependencyType.FS, lag=0.0)
    schedule.add_dependency("A4", "A5", DependencyType.FS, lag=0.0)
    print()
    
    # Validate
    schedule.validate()
    
    print("-" * 70)
    print("Schedule Analysis:")
    print(f"  Total Duration: {schedule.get_total_duration():.1f} days")
    print()
    
    # Display timing
    print("Activity Timing:")
    for activity_id in ["A1", "A2", "A3", "A4", "A5"]:
        activity = schedule.get_all_activities()[activity_id]
        print(f"  {activity.name}:")
        print(f"    Early Start: Day {activity.early_start:.1f}")
        print(f"    Early Finish: Day {activity.early_finish:.1f}")
        print(f"    Duration: {activity.duration} days")
        print(f"    Float: {activity.total_float:.1f} days")
        print()
    
    # Run simulation
    print("Running Monte Carlo Simulation (500 iterations)...")
    simulator = MonteCarloSimulator(schedule=schedule)
    results = simulator.run(iterations=500)
    
    print(f"\nSimulation Results:")
    print(f"  Mean Duration: {results.mean_duration:.1f} days")
    print(f"  P50:  {results.p50:.1f} days")
    print(f"  P80:  {results.p80:.1f} days")
    print(f"  P90:  {results.p90:.1f} days")
    print()
    
    # Critical path
    critical_path = schedule.get_critical_path()
    print(f"Critical Path ({len(critical_path)} activities):")
    for activity_id in critical_path:
        activity = schedule.get_all_activities()[activity_id]
        print(f"  → {activity.name}")
    
    print()
    print("=" * 70)
    print("Dependency Types Summary:")
    print()
    print("  FS (Finish-to-Start):")
    print("    • A must finish before B starts")
    print("    • Use for: sequential work, mandatory delays")
    print()
    print("  SS (Start-to-Start):")
    print("    • B starts X days after A starts")
    print("    • Use for: parallel work with offset")
    print()
    print("  FF (Finish-to-Finish):")
    print("    • Both activities finish together (±lag)")
    print("    • Use for: synchronized completion, fast-tracking")
    print()
    print("  SF (Start-to-Finish):")
    print("    • A starts before B finishes")
    print("    • Use for: just-in-time delivery, handoffs")
    print()
    print("  Lags:")
    print("    • Positive lag = delay (mandatory waiting)")
    print("    • Negative lag = lead (fast-tracking)")
    print("=" * 70)


if __name__ == "__main__":
    main()


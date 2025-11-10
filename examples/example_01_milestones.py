"""Example 1: Using Milestones

Milestones are zero-duration markers used to track key events, phase gates,
or decision points in a project. This example shows how to create and use
milestones in your schedule.

New in v1.1:
- is_milestone flag
- milestone_type for classification
- Milestones can be on the critical path
"""

from rhizk import Schedule, MonteCarloSimulator


def main():
    print("=" * 70)
    print("Example 1: Milestones in Project Schedules")
    print("=" * 70)
    print()
    
    # Create a simple software release schedule
    schedule = Schedule(name="Software Release v2.0")
    
    # Phase 1: Planning
    schedule.add_activity(
        id="A1",
        name="Requirements Analysis",
        duration=5,
        optimistic=4,
        most_likely=5,
        pessimistic=7
    )
    
    # Milestone: Requirements Approved
    schedule.add_activity(
        id="M1",
        name="Requirements Approved",
        duration=0,  # Milestones have zero duration
        is_milestone=True,
        milestone_type="Phase Gate"
    )
    
    # Phase 2: Development
    schedule.add_activity(
        id="A2",
        name="Development",
        duration=15,
        optimistic=12,
        most_likely=15,
        pessimistic=20
    )
    
    # Milestone: Code Complete
    schedule.add_activity(
        id="M2",
        name="Code Complete",
        duration=0,
        is_milestone=True,
        milestone_type="Technical Milestone"
    )
    
    # Phase 3: Testing
    schedule.add_activity(
        id="A3",
        name="QA Testing",
        duration=8,
        optimistic=6,
        most_likely=8,
        pessimistic=12
    )
    
    # Milestone: Release Ready
    schedule.add_activity(
        id="M3",
        name="Release Ready",
        duration=0,
        is_milestone=True,
        milestone_type="Go/No-Go Decision"
    )
    
    # Define dependencies
    schedule.add_dependency("A1", "M1")
    schedule.add_dependency("M1", "A2")
    schedule.add_dependency("A2", "M2")
    schedule.add_dependency("M2", "A3")
    schedule.add_dependency("A3", "M3")
    
    # Validate and analyze
    schedule.validate()
    
    print("Schedule Overview:")
    print(f"  Total Activities: {len(schedule.get_all_activities())}")
    print(f"  Project Duration: {schedule.get_total_duration():.1f} days")
    print()
    
    # Display all activities including milestones
    print("Activity List:")
    for activity_id, activity in schedule.get_all_activities().items():
        milestone_marker = " [MILESTONE]" if activity.is_milestone else ""
        print(f"  {activity_id}: {activity.name}{milestone_marker}")
        if activity.is_milestone and activity.milestone_type:
            print(f"       Type: {activity.milestone_type}")
        print(f"       Duration: {activity.duration} days")
        print(f"       Early Start: Day {activity.early_start:.1f}")
        print(f"       Float: {activity.total_float:.1f} days")
        print()
    
    # Check critical path - milestones can be critical!
    critical_path = schedule.get_critical_path()
    print("Critical Path:")
    print(f"  {len(critical_path)} activities/milestones")
    
    milestone_count = sum(
        1 for aid in critical_path 
        if schedule.get_all_activities()[aid].is_milestone
    )
    print(f"  {milestone_count} milestones on critical path")
    print()
    
    # Run simulation
    print("Running Monte Carlo Simulation (500 iterations)...")
    simulator = MonteCarloSimulator(schedule=schedule)
    results = simulator.run(iterations=500)
    
    print(f"\nSimulation Results:")
    print(f"  Mean Duration: {results.mean_duration:.1f} days")
    print(f"  P50 (Median):  {results.p50:.1f} days")
    print(f"  P90:           {results.p90:.1f} days")
    print()
    
    # Milestone dates (deterministic part)
    print("Milestone Schedule:")
    for activity_id, activity in schedule.get_all_activities().items():
        if activity.is_milestone:
            print(f"  {activity.name}:")
            print(f"    Target Date: Day {activity.early_start:.1f}")
            print(f"    Type: {activity.milestone_type}")
    
    print()
    print("=" * 70)
    print("Key Takeaways:")
    print("  • Milestones have zero duration (duration=0)")
    print("  • Use is_milestone=True flag")
    print("  • Classify with milestone_type")
    print("  • Milestones can be on the critical path")
    print("  • Perfect for phase gates, approvals, and decision points")
    print("=" * 70)


if __name__ == "__main__":
    main()


"""Example 6: Simple Integration of All Features

A straightforward example showing how all Tier 1 features work together
in a realistic project scenario.

This example demonstrates:
1. WBS hierarchy
2. Milestones
3. Advanced dependencies (SS, FF) with lags
4. Activity constraints
5. Baseline management
6. Simulation with all features
"""

from datetime import date

from rhizk import Schedule, MonteCarloSimulator
from rhizk.core.constraint import ConstraintType
from rhizk.core.dependency import DependencyType


def main():
    print("=" * 70)
    print("Example 6: Simple Integration - Marketing Campaign Launch")
    print("=" * 70)
    print()
    
    # Create schedule
    schedule = Schedule(name="Q2 Marketing Campaign")
    
    # ==================================================================
    # Phase 1: Planning (WBS 1)
    # ==================================================================
    schedule.add_activity(
        id="PLAN",
        name="Planning Phase",
        duration=0,
        wbs_code="1",
        is_summary=True
    )
    
    schedule.add_activity(
        id="A1",
        name="Market Research",
        duration=5,
        optimistic=4,
        most_likely=5,
        pessimistic=7,
        parent_wbs="1",
        wbs_code="1.1"
    )
    
    schedule.add_activity(
        id="M1",
        name="Research Approved",
        duration=0,
        is_milestone=True,
        milestone_type="Decision Point",
        parent_wbs="1",
        wbs_code="1.2"
    )
    
    # ==================================================================
    # Phase 2: Creation (WBS 2)
    # ==================================================================
    schedule.add_activity(
        id="CREATE",
        name="Content Creation",
        duration=0,
        wbs_code="2",
        is_summary=True
    )
    
    # Creative work can start 2 days after research starts (SS with lag)
    schedule.add_activity(
        id="A2",
        name="Creative Design",
        duration=10,
        optimistic=8,
        most_likely=10,
        pessimistic=15,
        parent_wbs="2",
        wbs_code="2.1"
    )
    
    # Content writing starts 1 day after creative (fast-track)
    schedule.add_activity(
        id="A3",
        name="Content Writing",
        duration=8,
        optimistic=6,
        most_likely=8,
        pessimistic=12,
        parent_wbs="2",
        wbs_code="2.2"
    )
    
    schedule.add_activity(
        id="M2",
        name="Content Ready",
        duration=0,
        is_milestone=True,
        milestone_type="Deliverable",
        parent_wbs="2",
        wbs_code="2.3"
    )
    
    # ==================================================================
    # Phase 3: Launch (WBS 3)
    # ==================================================================
    schedule.add_activity(
        id="LAUNCH",
        name="Launch Phase",
        duration=0,
        wbs_code="3",
        is_summary=True
    )
    
    # Media buy cannot start before budget approval date
    schedule.add_activity(
        id="A4",
        name="Media Buying",
        duration=5,
        optimistic=4,
        most_likely=5,
        pessimistic=7,
        parent_wbs="3",
        wbs_code="3.1",
        constraint_type=ConstraintType.SNET,
        constraint_date=date(2025, 4, 1)  # Budget approved April 1
    )
    
    schedule.add_activity(
        id="A5",
        name="Campaign Launch",
        duration=3,
        optimistic=2,
        most_likely=3,
        pessimistic=5,
        parent_wbs="3",
        wbs_code="3.2"
    )
    
    # Must launch by this date
    schedule.add_activity(
        id="M3",
        name="Campaign Live",
        duration=0,
        is_milestone=True,
        milestone_type="Go-Live",
        parent_wbs="3",
        wbs_code="3.3",
        constraint_type=ConstraintType.MFO,
        constraint_date=date(2025, 4, 30)  # Must launch by month end
    )
    
    # ==================================================================
    # Dependencies
    # ==================================================================
    
    # Planning phase
    schedule.add_dependency("A1", "M1")
    
    # Creative work starts 2 days after research starts (parallel with overlap)
    schedule.add_dependency("A1", "A2", DependencyType.SS, lag=2.0)
    
    # Content must finish when creative finishes (synchronized)
    schedule.add_dependency("A2", "A3", DependencyType.FF, lag=0.0)
    
    # Both must be done for milestone
    schedule.add_dependency("A2", "M2")
    schedule.add_dependency("A3", "M2")
    
    # Launch preparations
    schedule.add_dependency("M2", "A4")
    schedule.add_dependency("A4", "A5")
    schedule.add_dependency("A5", "M3")
    
    # Validate
    schedule.validate()
    
    print("Project Created with:")
    print(f"  • {len([a for a in schedule.get_all_activities().values() if not a.is_milestone])} activities")
    print(f"  • {len([a for a in schedule.get_all_activities().values() if a.is_milestone])} milestones")
    print(f"  • {len([a for a in schedule.get_all_activities().values() if a.is_summary])} summary tasks")
    print(f"  • 3 WBS phases")
    print()
    
    # Display schedule
    print("Schedule Overview:")
    print("-" * 70)
    
    for wbs_code in ["1", "2", "3"]:
        wbs_id = {"1": "PLAN", "2": "CREATE", "3": "LAUNCH"}[wbs_code]
        phase = schedule.get_all_activities()[wbs_id]
        
        print(f"\n{phase.wbs_code}. {phase.name}")
        
        children = schedule.get_wbs_children(wbs_code)
        for child_id in children:
            child = schedule.get_all_activities()[child_id]
            marker = "[MILESTONE]" if child.is_milestone else ""
            print(f"  {child.wbs_code} {child.name} {marker}")
            
            if not child.is_milestone:
                print(f"       Duration: {child.duration} days")
            
            if child.constraint:
                print(f"       Constraint: {child.constraint.constraint_type.value}")
    
    print()
    
    # Set baseline
    print("\nBaseline Management:")
    print("-" * 70)
    
    schedule.set_baseline("Approved Marketing Plan")
    baseline = schedule.get_baseline()
    
    print(f"✓ Baseline: {baseline.name}")
    print(f"✓ Duration: {baseline.total_duration:.1f} days")
    print(f"✓ Timestamp: {baseline.timestamp.strftime('%Y-%m-%d')}")
    print()
    
    # Critical path
    print("Critical Path:")
    print("-" * 70)
    
    critical_path = schedule.get_critical_path()
    for activity_id in critical_path:
        activity = schedule.get_all_activities()[activity_id]
        marker = "[MILESTONE]" if activity.is_milestone else ""
        print(f"  → {activity.name} {marker}")
    print()
    
    # Run simulation
    print("Running Monte Carlo Simulation:")
    print("-" * 70)
    
    simulator = MonteCarloSimulator(schedule=schedule)
    results = simulator.run(iterations=1000)
    
    print(f"\nResults (1000 iterations):")
    print(f"  Baseline:     {baseline.total_duration:.1f} days")
    print(f"  Mean:         {results.mean_duration:.1f} days")
    print(f"  P50 (Median): {results.p50:.1f} days")
    print(f"  P80:          {results.p80:.1f} days")
    print(f"  P90:          {results.p90:.1f} days")
    print()
    
    # Probability of meeting deadline
    deadline_days = date(2025, 4, 30).toordinal()
    on_time = sum(1 for d in results.durations if d <= deadline_days)
    on_time_pct = (on_time / results.iterations) * 100
    
    print(f"Probability of meeting April 30 deadline: {on_time_pct:.1f}%")
    print()
    
    # Feature summary
    print("=" * 70)
    print("Features Demonstrated:")
    print()
    print("✓ WBS Hierarchy:")
    print("  - 3-level structure (phases, activities)")
    print("  - Summary tasks with rollup")
    print()
    print("✓ Milestones:")
    print("  - 3 milestones marking key events")
    print("  - Different milestone types")
    print("  - Included in critical path")
    print()
    print("✓ Advanced Dependencies:")
    print("  - SS (Start-to-Start) for parallel work")
    print("  - FF (Finish-to-Finish) for synchronized completion")
    print("  - Lags for overlapping activities")
    print()
    print("✓ Activity Constraints:")
    print("  - SNET for budget approval date")
    print("  - MFO for hard launch deadline")
    print()
    print("✓ Baseline Management:")
    print("  - Snapshot of approved plan")
    print("  - Variance tracking capability")
    print()
    print("✓ Integrated Simulation:")
    print("  - All features work together")
    print("  - Realistic probabilistic analysis")
    print("=" * 70)


if __name__ == "__main__":
    main()


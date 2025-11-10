"""Example 4: Baseline Management

Baselines are snapshots of your schedule at a specific point in time.
They allow you to track changes, calculate variances, and measure
performance against the original plan.

New in v1.1:
- Baseline class for schedule snapshots
- Variance calculation
- Multiple baseline support
- Timestamp tracking
"""

from rhizk import Schedule, MonteCarloSimulator


def main():
    print("=" * 70)
    print("Example 4: Baseline Management & Variance Tracking")
    print("=" * 70)
    print()
    
    # Create initial schedule
    schedule = Schedule(name="Website Redesign")
    
    print("Creating Initial Schedule:")
    print()
    
    schedule.add_activity(
        id="A1",
        name="Design Mockups",
        duration=10,
        optimistic=8,
        most_likely=10,
        pessimistic=15
    )
    
    schedule.add_activity(
        id="A2",
        name="Frontend Development",
        duration=15,
        optimistic=12,
        most_likely=15,
        pessimistic=20
    )
    
    schedule.add_activity(
        id="A3",
        name="Backend API",
        duration=12,
        optimistic=10,
        most_likely=12,
        pessimistic=18
    )
    
    schedule.add_activity(
        id="A4",
        name="Testing & QA",
        duration=8,
        optimistic=6,
        most_likely=8,
        pessimistic=12
    )
    
    schedule.add_activity(
        id="A5",
        name="Deployment",
        duration=3,
        optimistic=2,
        most_likely=3,
        pessimistic=5
    )
    
    # Dependencies
    schedule.add_dependency("A1", "A2")
    schedule.add_dependency("A1", "A3")
    schedule.add_dependency("A2", "A4")
    schedule.add_dependency("A3", "A4")
    schedule.add_dependency("A4", "A5")
    
    schedule.validate()
    
    initial_duration = schedule.get_total_duration()
    print(f"  Initial Project Duration: {initial_duration:.1f} days")
    print()
    
    # Set baseline (approved plan)
    print("Step 1: Setting Baseline")
    print("-" * 70)
    schedule.set_baseline("Approved Project Plan - Q1 2025")
    baseline = schedule.get_baseline()
    
    print(f"  ✓ Baseline created: '{baseline.name}'")
    print(f"  ✓ Timestamp: {baseline.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  ✓ Baseline Duration: {baseline.total_duration:.1f} days")
    print(f"  ✓ Activities Captured: {len(baseline.activities)}")
    print()
    
    # Display baseline details
    print("Baseline Activity Details:")
    for activity_id in ["A1", "A2", "A3", "A4", "A5"]:
        baseline_activity = baseline.get_activity(activity_id)
        print(f"  {baseline_activity.name}:")
        print(f"    Duration: {baseline_activity.duration} days")
        print(f"    Early Start: Day {baseline_activity.early_start:.1f}")
        print(f"    Early Finish: Day {baseline_activity.early_finish:.1f}")
    print()
    
    # Simulate project changes
    print("\nStep 2: Simulating Project Changes")
    print("-" * 70)
    print("Scenario: Scope changes require longer development...")
    print()
    
    # Create a new schedule with changes (in real project, you'd load and modify)
    changed_schedule = Schedule(name="Website Redesign - Updated")
    
    # Same activities but with updated durations
    changed_schedule.add_activity(
        id="A1",
        name="Design Mockups",
        duration=10,  # Unchanged
        optimistic=8,
        most_likely=10,
        pessimistic=15
    )
    
    changed_schedule.add_activity(
        id="A2",
        name="Frontend Development",
        duration=20,  # +5 days (scope increase)
        optimistic=16,
        most_likely=20,
        pessimistic=25
    )
    
    changed_schedule.add_activity(
        id="A3",
        name="Backend API",
        duration=15,  # +3 days (complexity)
        optimistic=12,
        most_likely=15,
        pessimistic=20
    )
    
    changed_schedule.add_activity(
        id="A4",
        name="Testing & QA",
        duration=10,  # +2 days (more features)
        optimistic=8,
        most_likely=10,
        pessimistic=14
    )
    
    changed_schedule.add_activity(
        id="A5",
        name="Deployment",
        duration=3,  # Unchanged
        optimistic=2,
        most_likely=3,
        pessimistic=5
    )
    
    # Same dependencies
    changed_schedule.add_dependency("A1", "A2")
    changed_schedule.add_dependency("A1", "A3")
    changed_schedule.add_dependency("A2", "A4")
    changed_schedule.add_dependency("A3", "A4")
    changed_schedule.add_dependency("A4", "A5")
    
    changed_schedule.validate()
    
    new_duration = changed_schedule.get_total_duration()
    print(f"  New Project Duration: {new_duration:.1f} days")
    print(f"  Variance: +{new_duration - initial_duration:.1f} days")
    print()
    
    # Calculate variances for each activity
    print("\nStep 3: Variance Analysis")
    print("-" * 70)
    print("Comparing current schedule to baseline:")
    print()
    
    for activity_id in ["A1", "A2", "A3", "A4", "A5"]:
        baseline_activity = baseline.get_activity(activity_id)
        current_activity = changed_schedule.get_all_activities()[activity_id]
        
        # Manual variance calculation
        duration_var = current_activity.duration - baseline_activity.duration
        start_var = current_activity.early_start - baseline_activity.early_start
        finish_var = current_activity.early_finish - baseline_activity.early_finish
        
        print(f"{current_activity.name}:")
        print(f"  Duration Variance: {duration_var:+.1f} days")
        print(f"  Start Variance:    {start_var:+.1f} days")
        print(f"  Finish Variance:   {finish_var:+.1f} days")
        
        if duration_var > 0:
            print(f"  ⚠️  Activity extended by {duration_var:.1f} days")
        elif duration_var < 0:
            print(f"  ✓ Activity shortened by {abs(duration_var):.1f} days")
        print()
    
    # Multiple baselines
    print("\nStep 4: Multiple Baseline Support")
    print("-" * 70)
    
    # Update the original schedule and set a new baseline
    schedule.set_baseline("Revised Plan - Q2 2025")
    new_baseline = schedule.get_baseline()
    
    print(f"New baseline created: '{new_baseline.name}'")
    print(f"Previous baseline was: '{baseline.name}'")
    print()
    print("Note: Only the most recent baseline is stored.")
    print("For multiple baseline tracking, save each to a file.")
    print()
    
    # Clear baseline
    print("\nStep 5: Baseline Operations")
    print("-" * 70)
    
    print("Operations available:")
    print("  • set_baseline(name)  - Create/update baseline")
    print("  • get_baseline()      - Retrieve current baseline")
    print("  • clear_baseline()    - Remove baseline")
    print()
    
    # Demonstrate clear
    schedule.clear_baseline()
    print("Baseline cleared.")
    print(f"Current baseline: {schedule.get_baseline()}")
    print()
    
    # Restore for final example
    schedule.set_baseline("Final Baseline")
    print("New baseline set for simulation...")
    print()
    
    # Run simulation with baseline tracking
    print("\nStep 6: Simulation with Baseline")
    print("-" * 70)
    print("Running Monte Carlo simulation (500 iterations)...")
    
    simulator = MonteCarloSimulator(schedule=schedule)
    results = simulator.run(iterations=500)
    
    baseline = schedule.get_baseline()
    print()
    print("Simulation Results vs. Baseline:")
    print(f"  Baseline Duration:    {baseline.total_duration:.1f} days")
    print(f"  Simulated Mean:       {results.mean_duration:.1f} days")
    print(f"  Mean Variance:        {results.mean_duration - baseline.total_duration:+.1f} days")
    print()
    print(f"  P50 (50% confidence): {results.p50:.1f} days")
    print(f"  P80 (80% confidence): {results.p80:.1f} days")
    print(f"  P90 (90% confidence): {results.p90:.1f} days")
    print()
    
    # Calculate probability of meeting baseline
    on_time_count = sum(1 for d in results.durations if d <= baseline.total_duration)
    on_time_pct = (on_time_count / results.iterations) * 100
    
    print(f"Probability of meeting baseline: {on_time_pct:.1f}%")
    
    print()
    print("=" * 70)
    print("Baseline Management Best Practices:")
    print()
    print("  1. Set baseline after schedule approval")
    print("  2. Track variances regularly")
    print("  3. Document reasons for changes")
    print("  4. Use simulation to predict future variance")
    print("  5. Save baselines to files for history")
    print("  6. Compare P80/P90 values to baseline for risk buffer")
    print("=" * 70)


if __name__ == "__main__":
    main()


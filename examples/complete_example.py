"""Complete example demonstrating all rhizk features.

This example shows how to use the rhizk package for comprehensive
schedule risk analysis using the new v1.0 API.
"""

from datetime import date
from rhizk import (
    Schedule,
    RiskRegister,
    MonteCarloSimulator,
    WorkingDays,
    calculate_sensitivity,
    calculate_criticality,
    calculate_significance,
)


def main():
    """Run complete schedule risk analysis example."""
    
    print("=" * 70)
    print("Rhizk - Complete Schedule Risk Analysis Example")
    print("=" * 70)
    print()
    
    # 1. CREATE SCHEDULE
    print("1. Creating project schedule...")
    
    # Configure working days calendar with holidays
    holidays = {date(2025, 1, 1), date(2025, 12, 25)}
    calendar = WorkingDays(holidays=holidays)
    
    # Create schedule
    schedule = Schedule(name="Software Release v2.0", calendar=calendar)
    
    # Add activities with three-point estimation
    schedule.add_activity(
        id="A1",
        name="Requirements",
        duration=5,
        optimistic=3,
        most_likely=5,
        pessimistic=8
    )
    schedule.add_activity(
        id="A2",
        name="Design",
        duration=10,
        optimistic=8,
        most_likely=10,
        pessimistic=15
    )
    schedule.add_activity(
        id="A3",
        name="Development",
        duration=30,
        optimistic=25,
        most_likely=30,
        pessimistic=40
    )
    schedule.add_activity(
        id="A4",
        name="Testing",
        duration=15,
        optimistic=12,
        most_likely=15,
        pessimistic=20
    )
    schedule.add_activity(
        id="A5",
        name="Deployment",
        duration=3,
        optimistic=2,
        most_likely=3,
        pessimistic=5
    )
    
    # Add dependencies (Finish-to-Start)
    schedule.add_dependency("A1", "A2")
    schedule.add_dependency("A2", "A3")
    schedule.add_dependency("A3", "A4")
    schedule.add_dependency("A4", "A5")
    
    # Validate schedule
    schedule.validate()
    
    print(f"   ✓ Created schedule with {len(schedule.get_all_activities())} activities")
    print(f"   ✓ Baseline duration: {schedule.get_total_duration():.1f} days")
    print(f"   ✓ Critical path: {', '.join(schedule.get_critical_path())}")
    print()
    
    # 2. CREATE RISK REGISTER
    print("2. Creating risk register...")
    
    risks = RiskRegister()
    
    # Add risks
    risks.add_risk(
        id="R1",
        name="API Changes",
        description="External API changes requiring rework",
        probability=0.3,
        impact_days=10,
        category="Technical",
        owner="Tech Lead"
    )
    
    risks.add_risk(
        id="R2",
        name="Testing Issues",
        description="Additional testing cycles needed",
        probability=0.5,
        impact_percent=0.25,  # 25% increase
        category="Quality",
        owner="QA Lead"
    )
    
    risks.add_risk(
        id="R3",
        name="Resource Unavailability",
        description="Key team member unavailable",
        probability=0.2,
        impact_days=8,
        category="Resource",
        owner="PM"
    )
    
    # Link risks to activities
    risks.link_risk_to_activity("R1", ["A3"])  # Development
    risks.link_risk_to_activity("R2", ["A4"])  # Testing
    risks.link_risk_to_activity("R3", ["A2", "A3"])  # Design and Development
    
    print(f"   ✓ Added {len(risks.get_all_risks())} risks")
    print()
    
    # 3. RUN MONTE CARLO SIMULATION
    print("3. Running Monte Carlo simulation...")
    
    simulator = MonteCarloSimulator(schedule=schedule, risk_register=risks)
    
    # Run 10,000 iterations with reproducible seed
    results = simulator.run(iterations=10000, seed=42, parallel=True)
    
    print(f"   ✓ Completed {results.iterations:,} iterations")
    print()
    
    # 4. ANALYZE RESULTS
    print("4. Simulation Results:")
    print("-" * 70)
    print(f"   Baseline Duration:    {schedule.get_total_duration():.1f} days")
    print(f"   Mean Duration:        {results.mean_duration:.1f} days")
    print(f"   Standard Deviation:   {results.std_deviation:.1f} days")
    print(f"   Minimum Duration:     {results.min_duration:.1f} days")
    print(f"   Maximum Duration:     {results.max_duration:.1f} days")
    print()
    print(f"   P50 (50% confidence): {results.p50:.1f} days")
    print(f"   P80 (80% confidence): {results.p80:.1f} days")
    print(f"   P90 (90% confidence): {results.p90:.1f} days")
    print()
    
    # Probability of meeting target
    target_duration = 70
    prob = results.probability_complete_by(target_duration)
    print(f"   Probability of completing by {target_duration} days: {prob:.1%}")
    print()
    
    # 5. ADVANCED ANALYTICS
    print("5. Advanced Analytics:")
    print("-" * 70)
    
    # Get activity names for display
    activity_names = {
        act.id: act.name for act in schedule.get_all_activities().values()
    }
    
    # Sensitivity Analysis
    print("\n   Sensitivity Analysis (Top 3 Schedule Drivers):")
    sensitivity = calculate_sensitivity(results, activity_names)
    for idx, (activity_id, data) in enumerate(list(sensitivity.items())[:3], 1):
        print(f"      {idx}. {data['name']:20s} Correlation: {data['correlation']:6.3f}")
    
    # Criticality Index
    print("\n   Criticality Index (Top 3 Critical Activities):")
    criticality = calculate_criticality(results, activity_names)
    for idx, (activity_id, data) in enumerate(list(criticality.items())[:3], 1):
        print(f"      {idx}. {data['name']:20s} Criticality: {data['criticality']:6.1%}")
    
    # Significance Index
    print("\n   Significance Index (Top 3 Time Consumers):")
    significance = calculate_significance(results, activity_names)
    for idx, (activity_id, data) in enumerate(list(significance.items())[:3], 1):
        print(f"      {idx}. {data['name']:20s} Significance: {data['significance']:6.1%} ({data['mean_duration']:.1f} days)")
    
    print()
    
    # 6. SAVE RESULTS
    print("6. Saving results...")
    
    # Save schedule and risks for future use
    schedule.save("example_schedule.json")
    risks.save("example_risks.json")
    
    print("   ✓ Saved schedule to example_schedule.json")
    print("   ✓ Saved risks to example_risks.json")
    print()
    
    # 7. RECOMMENDATIONS
    print("7. Recommendations:")
    print("-" * 70)
    print(f"   • Add buffer: {results.p90 - schedule.get_total_duration():.1f} days")
    print(f"     (to achieve 90% confidence)")
    print(f"   • Focus mitigation on: {list(sensitivity.keys())[0]}")
    print(f"     (highest schedule sensitivity)")
    print(f"   • Monitor closely: {list(criticality.keys())[0]}")
    print(f"     (highest criticality index)")
    print()
    
    print("=" * 70)
    print("Analysis Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()


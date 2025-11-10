"""Example 5: WBS (Work Breakdown Structure) Hierarchy

WBS organizes project work into a hierarchical structure, making it easier
to manage complex projects by breaking them into phases, deliverables, and
work packages.

New in v1.1:
- WBS codes (e.g., 1.2.3)
- Parent-child relationships
- Summary tasks with rolled-up durations
- WBS tree visualization
- Hierarchy validation
"""

from rhizk import Schedule, MonteCarloSimulator


def main():
    print("=" * 70)
    print("Example 5: WBS Hierarchy & Summary Tasks")
    print("=" * 70)
    print()
    
    # Create a project with hierarchical WBS
    schedule = Schedule(name="ERP System Implementation")
    
    print("Building WBS Hierarchy:")
    print()
    
    # ==================================================================
    # Level 1: Project Phases (Summary Tasks)
    # ==================================================================
    print("Level 1: Project Phases (Summary Tasks)")
    print("-" * 70)
    
    schedule.add_activity(
        id="WBS1",
        name="1. Planning Phase",
        duration=0,  # Summary tasks have zero base duration
        wbs_code="1",
        is_summary=True
    )
    
    schedule.add_activity(
        id="WBS2",
        name="2. Implementation Phase",
        duration=0,
        wbs_code="2",
        is_summary=True
    )
    
    schedule.add_activity(
        id="WBS3",
        name="3. Testing & Deployment",
        duration=0,
        wbs_code="3",
        is_summary=True
    )
    
    print("  ✓ Created 3 top-level phases")
    print()
    
    # ==================================================================
    # Level 2: Planning Activities
    # ==================================================================
    print("Level 2: Planning Activities (WBS 1.x)")
    print("-" * 70)
    
    schedule.add_activity(
        id="A1.1",
        name="Requirements Gathering",
        duration=15,
        optimistic=12,
        most_likely=15,
        pessimistic=20,
        parent_wbs="1",
        wbs_code="1.1"
    )
    
    schedule.add_activity(
        id="A1.2",
        name="Process Analysis",
        duration=10,
        optimistic=8,
        most_likely=10,
        pessimistic=15,
        parent_wbs="1",
        wbs_code="1.2"
    )
    
    schedule.add_activity(
        id="A1.3",
        name="Solution Design",
        duration=12,
        optimistic=10,
        most_likely=12,
        pessimistic=18,
        parent_wbs="1",
        wbs_code="1.3"
    )
    
    print("  ✓ Created 3 planning activities under WBS 1")
    print()
    
    # ==================================================================
    # Level 2: Implementation with Sub-levels
    # ==================================================================
    print("Level 2 & 3: Implementation (WBS 2.x)")
    print("-" * 70)
    
    # 2.1: Module A (with sub-activities)
    schedule.add_activity(
        id="WBS2.1",
        name="Module A - Finance",
        duration=0,
        parent_wbs="2",
        wbs_code="2.1",
        is_summary=True
    )
    
    schedule.add_activity(
        id="A2.1.1",
        name="Finance - Development",
        duration=20,
        optimistic=16,
        most_likely=20,
        pessimistic=28,
        parent_wbs="2.1",
        wbs_code="2.1.1"
    )
    
    schedule.add_activity(
        id="A2.1.2",
        name="Finance - Configuration",
        duration=8,
        optimistic=6,
        most_likely=8,
        pessimistic=12,
        parent_wbs="2.1",
        wbs_code="2.1.2"
    )
    
    # 2.2: Module B
    schedule.add_activity(
        id="WBS2.2",
        name="Module B - HR",
        duration=0,
        parent_wbs="2",
        wbs_code="2.2",
        is_summary=True
    )
    
    schedule.add_activity(
        id="A2.2.1",
        name="HR - Development",
        duration=18,
        optimistic=15,
        most_likely=18,
        pessimistic=25,
        parent_wbs="2.2",
        wbs_code="2.2.1"
    )
    
    schedule.add_activity(
        id="A2.2.2",
        name="HR - Configuration",
        duration=6,
        optimistic=5,
        most_likely=6,
        pessimistic=9,
        parent_wbs="2.2",
        wbs_code="2.2.2"
    )
    
    # 2.3: Integration
    schedule.add_activity(
        id="A2.3",
        name="System Integration",
        duration=15,
        optimistic=12,
        most_likely=15,
        pessimistic=22,
        parent_wbs="2",
        wbs_code="2.3"
    )
    
    print("  ✓ Created implementation activities under WBS 2")
    print("  ✓ Including 2 sub-modules (2.1 and 2.2) with their own activities")
    print()
    
    # ==================================================================
    # Level 2: Testing & Deployment
    # ==================================================================
    print("Level 2: Testing & Deployment (WBS 3.x)")
    print("-" * 70)
    
    schedule.add_activity(
        id="A3.1",
        name="System Testing",
        duration=12,
        optimistic=10,
        most_likely=12,
        pessimistic=18,
        parent_wbs="3",
        wbs_code="3.1"
    )
    
    schedule.add_activity(
        id="A3.2",
        name="User Acceptance Testing",
        duration=10,
        optimistic=8,
        most_likely=10,
        pessimistic=15,
        parent_wbs="3",
        wbs_code="3.2"
    )
    
    schedule.add_activity(
        id="A3.3",
        name="Go-Live & Support",
        duration=5,
        optimistic=4,
        most_likely=5,
        pessimistic=8,
        parent_wbs="3",
        wbs_code="3.3"
    )
    
    print("  ✓ Created 3 testing activities under WBS 3")
    print()
    
    # ==================================================================
    # Dependencies (simplified for example)
    # ==================================================================
    print("Adding Dependencies:")
    print("-" * 70)
    
    # Planning sequence
    schedule.add_dependency("A1.1", "A1.2")
    schedule.add_dependency("A1.2", "A1.3")
    
    # Planning to Implementation
    schedule.add_dependency("A1.3", "A2.1.1")
    schedule.add_dependency("A1.3", "A2.2.1")
    
    # Module work
    schedule.add_dependency("A2.1.1", "A2.1.2")
    schedule.add_dependency("A2.2.1", "A2.2.2")
    
    # Integration waits for modules
    schedule.add_dependency("A2.1.2", "A2.3")
    schedule.add_dependency("A2.2.2", "A2.3")
    
    # Testing sequence
    schedule.add_dependency("A2.3", "A3.1")
    schedule.add_dependency("A3.1", "A3.2")
    schedule.add_dependency("A3.2", "A3.3")
    
    print("  ✓ Dependencies defined")
    print()
    
    # Validate
    schedule.validate()
    
    # ==================================================================
    # WBS Analysis
    # ==================================================================
    print("\n" + "=" * 70)
    print("WBS HIERARCHY ANALYSIS")
    print("=" * 70)
    print()
    
    # 1. Display hierarchy
    print("1. WBS Structure:")
    print("-" * 70)
    
    for phase_id in ["WBS1", "WBS2", "WBS3"]:
        phase = schedule.get_all_activities()[phase_id]
        print(f"\n{phase.wbs_code} {phase.name}")
        
        # Get children
        children = schedule.get_wbs_children(phase.wbs_code)
        
        for child_id in children:
            child = schedule.get_all_activities()[child_id]
            print(f"  └─ {child.wbs_code} {child.name}")
            
            # Check for sub-children
            if child.is_summary:
                sub_children = schedule.get_wbs_children(child.wbs_code)
                for sub_id in sub_children:
                    sub = schedule.get_all_activities()[sub_id]
                    print(f"      └─ {sub.wbs_code} {sub.name}")
    
    print()
    
    # 2. WBS Rollup
    print("\n2. WBS Duration Rollup:")
    print("-" * 70)
    
    rollup = schedule.calculate_wbs_rollup()
    
    for wbs_id in ["WBS1", "WBS2", "WBS3", "WBS2.1", "WBS2.2"]:
        activity = schedule.get_all_activities()[wbs_id]
        rolled_duration = rollup.get(wbs_id, 0)
        print(f"{activity.wbs_code} {activity.name}:")
        print(f"  Rolled-up Duration: {rolled_duration:.1f} days")
        print(f"  (Span from earliest child start to latest child finish)")
        print()
    
    # 3. Project Statistics
    print("\n3. Project Statistics:")
    print("-" * 70)
    
    all_activities = schedule.get_all_activities()
    summary_tasks = [act for act in all_activities.values() if act.is_summary]
    work_packages = [act for act in all_activities.values() if not act.is_summary]
    
    print(f"Total Activities: {len(all_activities)}")
    print(f"  Summary Tasks: {len(summary_tasks)}")
    print(f"  Work Packages: {len(work_packages)}")
    print()
    print(f"Project Duration: {schedule.get_total_duration():.1f} days")
    print()
    
    # 4. Critical Path by WBS
    print("\n4. Critical Path by WBS Phase:")
    print("-" * 70)
    
    critical_path = schedule.get_critical_path()
    
    for phase_code in ["1", "2", "3"]:
        phase_critical = [
            aid for aid in critical_path
            if all_activities[aid].wbs_code and 
            all_activities[aid].wbs_code.startswith(phase_code + ".")
        ]
        
        phase = schedule.get_all_activities()[f"WBS{phase_code}"]
        print(f"\n{phase.name}:")
        
        if phase_critical:
            for activity_id in phase_critical:
                activity = all_activities[activity_id]
                print(f"  • {activity.wbs_code} {activity.name}")
        else:
            print(f"  No activities on critical path")
    
    # 5. WBS Tree (JSON-like structure)
    print("\n\n5. WBS Tree Structure:")
    print("-" * 70)
    
    tree = schedule.get_wbs_tree()
    
    print(f"Root nodes: {len(tree['roots'])}")
    
    for root in tree['roots']:
        print_tree(root, indent=0)
    
    print()
    
    # Run simulation
    print("\n6. Monte Carlo Simulation:")
    print("-" * 70)
    print("Running simulation (500 iterations)...")
    
    simulator = MonteCarloSimulator(schedule=schedule)
    results = simulator.run(iterations=500)
    
    print(f"\nResults:")
    print(f"  Mean Duration: {results.mean_duration:.1f} days")
    print(f"  P50: {results.p50:.1f} days")
    print(f"  P80: {results.p80:.1f} days")
    print(f"  P90: {results.p90:.1f} days")
    
    print()
    print("=" * 70)
    print("WBS Best Practices:")
    print()
    print("  • Use hierarchical codes (1, 1.1, 1.1.1)")
    print("  • Summary tasks have zero base duration")
    print("  • Durations roll up from children to parents")
    print("  • Keep hierarchy 3-4 levels deep maximum")
    print("  • Align WBS with project organization")
    print("  • Use WBS codes consistently")
    print("=" * 70)


def print_tree(node, indent=0):
    """Helper function to print WBS tree."""
    prefix = "  " * indent + "└─ "
    name = node.get('name', 'Unknown')
    wbs = node.get('wbs_code', '')
    print(f"{prefix}{wbs} {name}")
    
    for child in node.get('children', []):
        print_tree(child, indent + 1)


if __name__ == "__main__":
    main()


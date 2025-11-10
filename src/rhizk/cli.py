"""Command-line interface for rhizk.

This module provides a CLI for running schedule risk analysis,
generating visualizations, and validating schedules.
"""

import json
import sys
from pathlib import Path
from typing import Optional

try:
    import click
    from rich.console import Console
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich.table import Table
    _HAS_CLI = True
except ImportError:
    _HAS_CLI = False
    click = None
    Console = None

from . import __version__
from .core.schedule import Schedule
from .risk.risk_register import RiskRegister
from .simulation.simulator import MonteCarloSimulator
from .analysis import calculate_sensitivity, calculate_criticality, calculate_significance
from .utils.exceptions import RhizkError


if not _HAS_CLI:
    print("CLI dependencies not installed. Install with: pip install rhizk[cli]")
    sys.exit(1)


console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="rhizk")
def cli():
    """Rhizk - Schedule Risk Analysis for Capital Projects.
    
    A Python package for performing Monte Carlo-based Schedule Risk Analysis
    on project schedules.
    """
    pass


@cli.command()
@click.argument("schedule_file", type=click.Path(exists=True))
@click.option(
    "--risk-register",
    "-r",
    type=click.Path(exists=True),
    help="Path to risk register JSON file"
)
@click.option(
    "--iterations",
    "-i",
    default=1000,
    help="Number of Monte Carlo iterations (default: 1000)"
)
@click.option(
    "--seed",
    "-s",
    type=int,
    help="Random seed for reproducibility"
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    help="Path to save results JSON"
)
@click.option(
    "--parallel/--no-parallel",
    default=True,
    help="Enable/disable parallel execution (default: enabled)"
)
def analyze(
    schedule_file: str,
    risk_register: Optional[str],
    iterations: int,
    seed: Optional[int],
    output: Optional[str],
    parallel: bool,
):
    """Run Monte Carlo schedule risk analysis.
    
    Example:
        rhizk analyze schedule.json --iterations 5000 --output results.json
    """
    try:
        console.print(f"\n[bold cyan]Rhizk Schedule Risk Analysis v{__version__}[/bold cyan]\n")
        
        # Load schedule
        console.print(f"[yellow]Loading schedule from {schedule_file}...[/yellow]")
        schedule = Schedule.load(schedule_file)
        console.print(f"[green]✓[/green] Loaded schedule: {schedule.name}")
        console.print(f"  Activities: {len(schedule.get_all_activities())}")
        
        # Load risk register if provided
        risk_reg = None
        if risk_register:
            console.print(f"[yellow]Loading risk register from {risk_register}...[/yellow]")
            risk_reg = RiskRegister.load(risk_register)
            console.print(f"[green]✓[/green] Loaded {len(risk_reg.get_all_risks())} risks")
        
        # Create simulator
        simulator = MonteCarloSimulator(schedule=schedule, risk_register=risk_reg)
        
        # Run simulation with progress bar
        console.print(f"\n[yellow]Running {iterations:,} Monte Carlo iterations...[/yellow]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=console
        ) as progress:
            task = progress.add_task("Simulating...", total=iterations)
            
            def progress_callback(current: int, total: int, message: str = "") -> None:
                progress.update(task, completed=current)
            
            results = simulator.run(
                iterations=iterations,
                seed=seed,
                progress_callback=progress_callback,
                parallel=parallel
            )
        
        console.print(f"[green]✓[/green] Simulation complete!\n")
        
        # Display results table
        table = Table(title="Simulation Results", show_header=True)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta", justify="right")
        
        table.add_row("Mean Duration", f"{results.mean_duration:.2f} days")
        table.add_row("Std Deviation", f"{results.std_deviation:.2f} days")
        table.add_row("P50 (Median)", f"{results.p50:.2f} days")
        table.add_row("P80", f"{results.p80:.2f} days")
        table.add_row("P90", f"{results.p90:.2f} days")
        table.add_row("Min Duration", f"{results.min_duration:.2f} days")
        table.add_row("Max Duration", f"{results.max_duration:.2f} days")
        
        console.print(table)
        console.print()
        
        # Calculate and display top drivers
        activity_names = {act.id: act.name for act in schedule.get_all_activities().values()}
        
        sensitivity = calculate_sensitivity(results, activity_names)
        criticality = calculate_criticality(results, activity_names)
        
        console.print("[bold]Top 5 Schedule Drivers (by Sensitivity):[/bold]")
        for idx, (activity_id, data) in enumerate(list(sensitivity.items())[:5], 1):
            console.print(f"  {idx}. {data['name']}: {data['correlation']:.3f}")
        
        console.print("\n[bold]Top 5 Critical Activities (by Criticality Index):[/bold]")
        for idx, (activity_id, data) in enumerate(list(criticality.items())[:5], 1):
            console.print(f"  {idx}. {data['name']}: {data['criticality']:.1%}")
        
        # Save results if output path provided
        if output:
            console.print(f"\n[yellow]Saving results to {output}...[/yellow]")
            
            output_data = {
                "summary": results.summary(),
                "analysis": {
                    "sensitivity": sensitivity,
                    "criticality": criticality,
                    "significance": calculate_significance(results, activity_names),
                }
            }
            
            with open(output, 'w') as f:
                json.dump(output_data, f, indent=2)
            
            console.print(f"[green]✓[/green] Results saved")
        
        console.print("\n[green]Analysis complete![/green]\n")
        
    except RhizkError as e:
        console.print(f"\n[red]Error:[/red] {e}\n", style="bold")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Unexpected error:[/red] {e}\n", style="bold")
        sys.exit(1)


@cli.command()
@click.argument("results_file", type=click.Path(exists=True))
@click.option(
    "--type",
    "-t",
    type=click.Choice(["histogram", "s-curve", "tornado"], case_sensitive=False),
    default="histogram",
    help="Type of visualization (default: histogram)"
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    required=True,
    help="Path to save the plot"
)
@click.option(
    "--metric",
    "-m",
    type=click.Choice(["sensitivity", "criticality", "significance"], case_sensitive=False),
    default="sensitivity",
    help="Metric for tornado chart (default: sensitivity)"
)
def visualize(
    results_file: str,
    type: str,
    output: str,
    metric: str,
):
    """Generate visualizations from simulation results.
    
    Example:
        rhizk visualize results.json --type histogram --output plot.png
    """
    try:
        from .visualization import plot_histogram, plot_s_curve, plot_tornado
        
        console.print(f"\n[bold cyan]Rhizk Visualization v{__version__}[/bold cyan]\n")
        
        # Load results (this is a simplified version - real implementation would need to
        # reconstruct SimulationResults from saved data)
        console.print(f"[yellow]Loading results from {results_file}...[/yellow]")
        
        with open(results_file, 'r') as f:
            data = json.load(f)
        
        console.print(f"[yellow]Generating {type} visualization...[/yellow]")
        
        # Note: This is a placeholder - actual implementation would require
        # properly reconstructing SimulationResults from JSON
        console.print("[yellow]Note: Visualization from saved results not yet fully implemented[/yellow]")
        console.print("[yellow]Please use the Python API for full visualization support[/yellow]")
        
        console.print(f"\n[green]Done![/green]\n")
        
    except ImportError:
        console.print("\n[red]Visualization dependencies not installed.[/red]", style="bold")
        console.print("Install with: pip install rhizk[viz]\n")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error:[/red] {e}\n", style="bold")
        sys.exit(1)


@cli.command()
@click.argument("schedule_file", type=click.Path(exists=True))
def validate(schedule_file: str):
    """Validate a schedule file for errors.
    
    Example:
        rhizk validate schedule.json
    """
    try:
        console.print(f"\n[bold cyan]Rhizk Schedule Validation v{__version__}[/bold cyan]\n")
        
        console.print(f"[yellow]Validating schedule from {schedule_file}...[/yellow]")
        
        # Load and validate schedule
        schedule = Schedule.load(schedule_file)
        schedule.validate()
        
        # Get schedule statistics
        activities = schedule.get_all_activities()
        critical_path = schedule.get_critical_path()
        total_duration = schedule.get_total_duration()
        
        console.print(f"[green]✓[/green] Schedule validation passed!\n")
        
        # Display schedule info
        table = Table(title="Schedule Information", show_header=True)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Schedule Name", schedule.name)
        table.add_row("Total Activities", str(len(activities)))
        table.add_row("Critical Path Length", str(len(critical_path)))
        table.add_row("Baseline Duration", f"{total_duration:.2f} days")
        
        console.print(table)
        console.print()
        
        console.print("[bold]Critical Path:[/bold]")
        for activity_id in critical_path:
            activity = activities[activity_id]
            console.print(f"  → {activity.name} ({activity.id}): {activity.duration} days")
        
        console.print("\n[green]Validation complete![/green]\n")
        
    except RhizkError as e:
        console.print(f"\n[red]Validation failed:[/red] {e}\n", style="bold")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error:[/red] {e}\n", style="bold")
        sys.exit(1)


if __name__ == "__main__":
    cli()


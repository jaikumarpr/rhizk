"""Monte Carlo simulator orchestrator.

This module provides the high-level MonteCarloSimulator class that
orchestrates parallel simulation execution.
"""

from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from typing import Optional

from ..config import settings
from ..core.protocols import ProgressCallback
from ..core.schedule import Schedule
from ..risk.risk_register import RiskRegister
from ..utils.exceptions import SimulationError
from ..utils.logging import get_logger, log_performance
from .batch import aggregate_batch_results, chunk_workload, get_optimal_workers
from .engine import RiskSnapshot, ScheduleSnapshot, simulate_batch
from .results import SimulationResults

logger = get_logger(__name__)


class MonteCarloSimulator:
    """High-level orchestrator for Monte Carlo schedule risk analysis.
    
    This class manages the execution of Monte Carlo simulations, including
    parallel processing, progress tracking, and result aggregation. It
    supports both three-point estimation and explicit risk registers.
    
    Args:
        schedule: Project schedule to simulate
        risk_register: Optional risk register with explicit risks
        
    Example:
        >>> schedule = Schedule(name="Project Alpha")
        >>> schedule.add_activity(id="A1", name="Design", duration=10)
        >>> simulator = MonteCarloSimulator(schedule=schedule)
        >>> results = simulator.run(iterations=1000, seed=42)
        >>> print(f"Mean duration: {results.mean_duration:.2f}")
        Mean duration: 10.00
    """
    
    def __init__(
        self,
        schedule: Schedule,
        risk_register: Optional[RiskRegister] = None,
    ) -> None:
        """Initialize Monte Carlo simulator.
        
        Args:
            schedule: Schedule to simulate
            risk_register: Optional risk register
        """
        self.schedule = schedule
        self.risk_register = risk_register
        
        # Validate schedule
        self.schedule.validate()
    
    def _create_schedule_snapshot(self) -> ScheduleSnapshot:
        """Create immutable schedule snapshot for workers.
        
        Returns:
            ScheduleSnapshot
        """
        return ScheduleSnapshot(
            activities=self.schedule.get_all_activities(),
            topological_order=self.schedule._topological_sort(),
        )
    
    def _create_risk_snapshot(self) -> Optional[RiskSnapshot]:
        """Create immutable risk snapshot for workers.
        
        Returns:
            RiskSnapshot or None if no risk register
        """
        if not self.risk_register:
            return None
        
        return RiskSnapshot(
            risks=self.risk_register.get_all_risks(),
            activity_risks={
                activity_id: [risk.id for risk in self.risk_register.get_risks_for_activity(activity_id)]
                for activity_id in self.schedule.get_all_activities().keys()
            },
        )
    
    @log_performance()
    def run(
        self,
        iterations: int = 1000,
        seed: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        parallel: bool = True,
    ) -> SimulationResults:
        """Run Monte Carlo simulation.
        
        Args:
            iterations: Number of iterations to simulate
            seed: Optional random seed for reproducibility
            progress_callback: Optional callback for progress updates
            parallel: Whether to use parallel execution (default: True)
            
        Returns:
            SimulationResults with analysis
            
        Raises:
            SimulationError: If simulation fails
        """
        logger.info(
            f"Starting Monte Carlo simulation: "
            f"iterations={iterations}, seed={seed}, parallel={parallel}"
        )
        
        # Create snapshots
        schedule_snapshot = self._create_schedule_snapshot()
        risk_snapshot = self._create_risk_snapshot()
        
        # Determine if we should use parallel execution
        use_parallel = parallel and settings.enable_parallel and iterations >= 100
        
        try:
            if use_parallel:
                results = self._run_parallel(
                    schedule_snapshot,
                    risk_snapshot,
                    iterations,
                    seed,
                    progress_callback,
                )
            else:
                results = self._run_serial(
                    schedule_snapshot,
                    risk_snapshot,
                    iterations,
                    seed,
                    progress_callback,
                )
            
            logger.info(f"Simulation completed: mean duration={results.mean_duration:.2f}")
            return results
            
        except Exception as e:
            logger.error(f"Simulation failed: {e}")
            raise SimulationError(
                "Monte Carlo simulation failed",
                {"iterations": iterations, "error": str(e)}
            ) from e
    
    def _run_serial(
        self,
        schedule_snapshot: ScheduleSnapshot,
        risk_snapshot: Optional[RiskSnapshot],
        iterations: int,
        seed: Optional[int],
        progress_callback: Optional[ProgressCallback],
    ) -> SimulationResults:
        """Run simulation serially (single process).
        
        Args:
            schedule_snapshot: Schedule snapshot
            risk_snapshot: Risk snapshot
            iterations: Number of iterations
            seed: Random seed
            progress_callback: Progress callback
            
        Returns:
            SimulationResults
        """
        logger.info("Running simulation in serial mode")
        
        # Run all iterations in a single batch
        batch_result = simulate_batch(
            schedule_snapshot,
            risk_snapshot,
            iterations,
            seed,
        )
        
        if progress_callback:
            progress_callback(iterations, iterations, "Complete")
        
        return SimulationResults(
            durations=batch_result.durations,
            duration_records=batch_result.duration_records,
            criticality_counts=batch_result.criticality_counts,
            iterations=iterations,
            schedule_name=self.schedule.name,
            timestamp=datetime.now(),
            seed=seed,
        )
    
    def _run_parallel(
        self,
        schedule_snapshot: ScheduleSnapshot,
        risk_snapshot: Optional[RiskSnapshot],
        iterations: int,
        seed: Optional[int],
        progress_callback: Optional[ProgressCallback],
    ) -> SimulationResults:
        """Run simulation in parallel using multiple processes.
        
        Args:
            schedule_snapshot: Schedule snapshot
            risk_snapshot: Risk snapshot
            iterations: Number of iterations
            seed: Random seed
            progress_callback: Progress callback
            
        Returns:
            SimulationResults
        """
        # Determine optimal chunk size
        chunk_size = settings.get_optimal_chunk_size(iterations)
        workers = settings.max_workers or get_optimal_workers()
        
        logger.info(
            f"Running simulation in parallel mode: "
            f"workers={workers}, chunk_size={chunk_size}"
        )
        
        batch_results = []
        completed_iterations = 0
        
        try:
            with ProcessPoolExecutor(max_workers=workers) as executor:
                # Submit all chunks
                futures = []
                for chunk_idx, (start_iter, chunk_iterations) in enumerate(chunk_workload(iterations, chunk_size)):
                    # Generate unique seed for each chunk
                    chunk_seed = None if seed is None else seed + chunk_idx
                    
                    future = executor.submit(
                        simulate_batch,
                        schedule_snapshot,
                        risk_snapshot,
                        chunk_iterations,
                        chunk_seed,
                    )
                    futures.append((future, chunk_iterations))
                
                # Collect results as they complete
                for future, chunk_iterations in futures:
                    batch_result = future.result()
                    batch_results.append(batch_result)
                    
                    # Update progress
                    completed_iterations += chunk_iterations
                    if progress_callback:
                        progress_callback(
                            completed_iterations,
                            iterations,
                            f"Completed {completed_iterations}/{iterations} iterations"
                        )
        
        except Exception as e:
            logger.warning(f"Parallel execution failed: {e}. Falling back to serial mode.")
            # Fall back to serial execution
            return self._run_serial(
                schedule_snapshot,
                risk_snapshot,
                iterations,
                seed,
                progress_callback,
            )
        
        # Aggregate results
        all_durations, all_duration_records, total_criticality = aggregate_batch_results(batch_results)
        
        return SimulationResults(
            durations=all_durations,
            duration_records=all_duration_records,
            criticality_counts=total_criticality,
            iterations=iterations,
            schedule_name=self.schedule.name,
            timestamp=datetime.now(),
            seed=seed,
        )


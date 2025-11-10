"""Configuration management for rhizk package.

This module provides centralized configuration using Pydantic settings,
supporting environment variables and sensible defaults.
"""

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class RhizkSettings(BaseSettings):
    """Global configuration settings for rhizk package.
    
    Settings can be configured via environment variables with the RHIZK_ prefix,
    or by directly modifying the global settings instance.
    
    Example:
        >>> import os
        >>> os.environ["RHIZK_LOG_LEVEL"] = "DEBUG"
        >>> settings = RhizkSettings()
        >>> print(settings.log_level)
        'DEBUG'
    """
    
    model_config = SettingsConfigDict(
        env_prefix="RHIZK_",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Logging configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format",
    )
    enable_performance_logging: bool = Field(
        default=False,
        description="Enable performance measurement logging",
    )
    
    # Parallel execution configuration
    max_workers: Optional[int] = Field(
        default=None,
        description="Maximum number of worker processes (None = CPU count)",
    )
    chunk_size_multiplier: int = Field(
        default=4,
        description="Multiplier for calculating optimal chunk size (chunks per worker)",
    )
    min_chunk_size: int = Field(
        default=100,
        description="Minimum number of iterations per chunk",
    )
    enable_parallel: bool = Field(
        default=True,
        description="Enable parallel execution (disable for debugging)",
    )
    
    # Simulation defaults
    default_iterations: int = Field(
        default=1000,
        description="Default number of Monte Carlo iterations",
    )
    default_seed: Optional[int] = Field(
        default=None,
        description="Default random seed for reproducibility (None = random)",
    )
    
    # Memory management
    use_memory_mapping: bool = Field(
        default=False,
        description="Use memory-mapped arrays for very large simulations",
    )
    memory_threshold_gb: float = Field(
        default=4.0,
        description="Memory threshold (GB) for switching to memory-mapped mode",
    )
    
    def get_optimal_chunk_size(self, total_iterations: int) -> int:
        """Calculate optimal chunk size for parallel execution.
        
        Args:
            total_iterations: Total number of iterations to execute
            
        Returns:
            Optimal chunk size based on CPU count and configuration
        """
        cpu_count = self.max_workers or os.cpu_count() or 1
        chunk_size = max(
            self.min_chunk_size,
            total_iterations // (cpu_count * self.chunk_size_multiplier)
        )
        return chunk_size


# Global settings instance
settings = RhizkSettings()


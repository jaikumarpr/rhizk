"""Structured logging utilities for rhizk package.

This module provides enhanced logging capabilities with context injection,
performance measurement, and integration with Python's standard logging.
"""

import functools
import logging
import time
from typing import Any, Callable, Optional, TypeVar, cast

from ..config import settings

# Type variable for generic decorator
F = TypeVar("F", bound=Callable[..., Any])


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance.
    
    Args:
        name: Logger name (typically __name__ of the module)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Configure logger if not already done
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(settings.log_format)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(settings.log_level)
    
    return logger


class LogContext:
    """Context manager for adding structured context to log messages.
    
    Example:
        >>> logger = get_logger(__name__)
        >>> with LogContext(logger, activity_id="A1", iteration=100):
        ...     logger.info("Processing activity")
        INFO - Processing activity [activity_id=A1, iteration=100]
    """
    
    def __init__(self, logger: logging.Logger, **context: Any) -> None:
        """Initialize log context.
        
        Args:
            logger: Logger instance
            **context: Key-value pairs to add to log messages
        """
        self.logger = logger
        self.context = context
        self.old_factory: Optional[Callable[..., logging.LogRecord]] = None
    
    def __enter__(self) -> "LogContext":
        """Enter context manager."""
        self.old_factory = logging.getLogRecordFactory()
        
        def record_factory(*args: Any, **kwargs: Any) -> logging.LogRecord:
            record = cast(Callable[..., logging.LogRecord], self.old_factory)(*args, **kwargs)
            # Add context to message
            if self.context:
                context_str = ", ".join(f"{k}={v}" for k, v in self.context.items())
                record.msg = f"{record.msg} [{context_str}]"
            return record
        
        logging.setLogRecordFactory(record_factory)
        return self
    
    def __exit__(self, *args: Any) -> None:
        """Exit context manager."""
        if self.old_factory:
            logging.setLogRecordFactory(self.old_factory)


def log_performance(logger: Optional[logging.Logger] = None) -> Callable[[F], F]:
    """Decorator to measure and log function execution time.
    
    Args:
        logger: Optional logger instance (default: creates one from function module)
        
    Returns:
        Decorated function
        
    Example:
        >>> @log_performance()
        ... def expensive_operation():
        ...     time.sleep(1)
        >>> expensive_operation()
        INFO - expensive_operation completed in 1.00s
    """
    
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            nonlocal logger
            if logger is None:
                logger = get_logger(func.__module__)
            
            if not settings.enable_performance_logging:
                return func(*args, **kwargs)
            
            start_time = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                elapsed = time.perf_counter() - start_time
                logger.info(f"{func.__name__} completed in {elapsed:.2f}s")
                return result
            except Exception as e:
                elapsed = time.perf_counter() - start_time
                logger.error(f"{func.__name__} failed after {elapsed:.2f}s: {e}")
                raise
        
        return cast(F, wrapper)
    
    return decorator


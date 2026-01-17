"""
Logging configuration using Loguru.

Provides structured logging with file rotation and console output.
"""

import sys
from pathlib import Path
from typing import Literal

from loguru import logger


def setup_logging(
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO",
    log_dir: Path = Path("logs"),
) -> None:
    """
    Configure application logging.
    
    Args:
        log_level: Logging level
        log_dir: Directory for log files
    """
    # Remove default handler
    logger.remove()
    
    # Create logs directory
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Console handler with color
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True,
    )
    
    # File handler with rotation
    logger.add(
        log_dir / "app_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=log_level,
        backtrace=True,
        diagnose=True,
    )
    
    # Error file handler (only errors and above)
    logger.add(
        log_dir / "errors_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="90 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        backtrace=True,
        diagnose=True,
    )

"""
Centralized logging configuration for Atherius.

Provides structured logging with rotation, levels, and formatting.
Replaces print() statements throughout the application.
"""

import logging
import logging.handlers
import os
from pathlib import Path


# Create logs directory if it doesn't exist
LOGS_DIR = Path("logs")
LOGS_DIR.mkdir(exist_ok=True)


def setup_logger(name="atherius", level=logging.INFO):
    """
    Configure and return a logger instance.
    
    Args:
        name (str): Logger name (usually module name)
        level (int): Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers if logger already configured
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # Console handler - colored output for development
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    
    # File handler - rotating logs (10MB max, 5 backups)
    file_handler = logging.handlers.RotatingFileHandler(
        LOGS_DIR / "atherius.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)  # Log everything to file
    file_format = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_format)
    
    # Error file handler - separate file for errors
    error_handler = logging.handlers.RotatingFileHandler(
        LOGS_DIR / "atherius_errors.log",
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_format)
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    
    return logger


def get_logger(name=None):
    """
    Get a logger instance for a specific module.
    
    Args:
        name (str): Module name (use __name__ from calling module)
        
    Returns:
        logging.Logger: Logger instance
    """
    if name is None:
        name = "atherius"
    
    # Check if root logger is configured
    root_logger = logging.getLogger("atherius")
    if not root_logger.handlers:
        setup_logger("atherius")
    
    return logging.getLogger(name)


# Convenience functions for quick logging
def log_info(message, module="atherius"):
    """Log info message."""
    get_logger(module).info(message)


def log_warning(message, module="atherius"):
    """Log warning message."""
    get_logger(module).warning(message)


def log_error(message, module="atherius", exc_info=False):
    """Log error message."""
    get_logger(module).error(message, exc_info=exc_info)


def log_debug(message, module="atherius"):
    """Log debug message."""
    get_logger(module).debug(message)


def log_critical(message, module="atherius"):
    """Log critical message."""
    get_logger(module).critical(message)


# Initialize root logger on module import
setup_logger()

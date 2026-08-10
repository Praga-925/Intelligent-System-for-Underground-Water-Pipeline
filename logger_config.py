"""
Logging configuration for WaterGuard system.
Sets up both file and console logging with appropriate formats.
"""

import logging
import sys
from pathlib import Path


def setup_logging(log_file="waterguard.log", level=logging.INFO):
    """
    Configure logging for the WaterGuard application.
    
    Args:
        log_file (str): Path to log file
        level: Logging level (default: INFO)
    
    Returns:
        logging.Logger: Configured root logger
    """
    
    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )
    
    # Get root logger
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # File handler - logs everything
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler - logs INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    return logger


def get_logger(name):
    """
    Get a logger with the specified name.
    
    Args:
        name (str): Logger name (usually __name__)
    
    Returns:
        logging.Logger: Logger instance
    """
    return logging.getLogger(name)

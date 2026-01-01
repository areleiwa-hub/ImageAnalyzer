"""Logging configuration for the Image Analyzer tool."""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


class Logger:
    """Application-wide logging manager."""
    
    def __init__(
        self,
        name: str = "image_analyzer",
        level: str = "INFO",
        log_file: Optional[Path] = None,
        verbose: bool = False
    ):
        """
        Initialize logger with specified configuration.
        
        Args:
            name: Logger name
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional file path for log output
            verbose: Enable verbose logging
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # Clear any existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_level = logging.DEBUG if verbose else logging.INFO
        console_handler.setLevel(console_level)
        
        # Format for console (simple)
        console_format = logging.Formatter(
            '%(levelname)s: %(message)s'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler (if log file specified)
        if log_file:
            log_file = Path(log_file).expanduser()
            log_file.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            
            # Format for file (detailed)
            file_format = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
    
    def debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)
    
    def info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """Log error message."""
        self.logger.error(message)
    
    def critical(self, message: str) -> None:
        """Log critical message."""
        self.logger.critical(message)
    
    def log_api_request(self, endpoint: str, sanitized_key: str) -> None:
        """
        Log API request details (with sanitized credentials).
        
        Args:
            endpoint: API endpoint being called
            sanitized_key: Sanitized API key
        """
        self.debug(f"API Request to {endpoint}")
        self.debug(f"Using API key: {sanitized_key}")
    
    def log_api_response(self, status_code: int, success: bool) -> None:
        """
        Log API response details.
        
        Args:
            status_code: HTTP status code
            success: Whether the request was successful
        """
        if success:
            self.debug(f"API Response: {status_code} - Success")
        else:
            self.error(f"API Response: {status_code} - Failed")
    
    def log_image_processing(self, filepath: str, file_size_mb: float) -> None:
        """
        Log image processing details.
        
        Args:
            filepath: Path to the image file
            file_size_mb: File size in megabytes
        """
        self.info(f"Processing image: {filepath} ({file_size_mb:.2f} MB)")
    
    def log_analysis_complete(self, duration_seconds: float) -> None:
        """
        Log analysis completion.
        
        Args:
            duration_seconds: Time taken for analysis
        """
        self.info(f"Analysis completed in {duration_seconds:.2f} seconds")


def setup_logger(
    verbose: bool = False,
    log_file: Optional[str] = None
) -> Logger:
    """
    Set up and configure the application logger.
    
    Args:
        verbose: Enable verbose logging
        log_file: Optional path to log file
        
    Returns:
        Configured Logger instance
    """
    level = "DEBUG" if verbose else "INFO"
    log_path = Path(log_file).expanduser() if log_file else None
    
    return Logger(
        name="image_analyzer",
        level=level,
        log_file=log_path,
        verbose=verbose
    )
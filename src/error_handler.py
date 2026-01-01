"""Error handling module for the Image Analyzer tool."""

from enum import Enum
from typing import Optional, List


class ErrorCode(Enum):
    """Error codes for different failure scenarios."""
    SUCCESS = 0
    GENERAL_ERROR = 1
    INVALID_ARGUMENTS = 2
    FILE_NOT_FOUND = 3
    INVALID_FORMAT = 4
    API_ERROR = 5
    CONFIG_ERROR = 6
    NETWORK_ERROR = 7


class ImageAnalyzerError(Exception):
    """Base exception for all Image Analyzer errors."""
    
    def __init__(
        self,
        message: str,
        code: ErrorCode,
        suggestions: Optional[List[str]] = None
    ):
        """
        Initialize error with message, code, and optional suggestions.
        
        Args:
            message: Human-readable error message
            code: Error code enum value
            suggestions: List of actionable suggestions for the user
        """
        self.message = message
        self.code = code
        self.suggestions = suggestions or []
        super().__init__(self.message)


class FileNotFoundError(ImageAnalyzerError):
    """Raised when an image file cannot be found."""
    
    def __init__(self, filepath: str):
        super().__init__(
            f"Image file not found: '{filepath}'",
            ErrorCode.FILE_NOT_FOUND,
            [
                "Check that the file path is correct",
                "Verify the file exists and is accessible",
                "Use an absolute path if relative path fails"
            ]
        )


class InvalidFormatError(ImageAnalyzerError):
    """Raised when an image format is not supported."""
    
    def __init__(self, format_name: str, supported_formats: List[str]):
        formats_str = ", ".join(supported_formats)
        super().__init__(
            f"Unsupported image format: '{format_name}'",
            ErrorCode.INVALID_FORMAT,
            [
                f"Supported formats: {formats_str}",
                "Convert the image to a supported format",
                "Check the file extension matches the actual format"
            ]
        )


class FileSizeError(ImageAnalyzerError):
    """Raised when an image file is too large."""
    
    def __init__(self, file_size_mb: float, max_size_mb: int):
        super().__init__(
            f"Image file size ({file_size_mb:.1f} MB) exceeds maximum limit ({max_size_mb} MB)",
            ErrorCode.INVALID_FORMAT,
            [
                "Compress the image using image editing software",
                "Reduce image dimensions",
                "Convert to a more efficient format (e.g., JPEG)"
            ]
        )


class APIError(ImageAnalyzerError):
    """Raised when API communication fails."""
    
    def __init__(self, status_code: int, message: str):
        suggestions = []
        
        if status_code == 401:
            suggestions = [
                "Verify your API key is correct",
                "Check that the API key has not expired",
                "Ensure the API key is properly set in config or environment"
            ]
        elif status_code == 403:
            suggestions = [
                "Check your API permissions",
                "Verify your account has access to this service",
                "Check if you've exceeded your quota"
            ]
        elif status_code == 429:
            suggestions = [
                "Wait a moment and try again",
                "You may be hitting rate limits",
                "Consider reducing request frequency"
            ]
        elif status_code >= 500:
            suggestions = [
                "The API service may be temporarily unavailable",
                "Wait a moment and try again",
                "Check the service status page"
            ]
        else:
            suggestions = [
                "Check your internet connection",
                "Verify the API endpoint is correct",
                "Try again in a few moments"
            ]
        
        super().__init__(
            f"API request failed with status {status_code}: {message}",
            ErrorCode.API_ERROR,
            suggestions
        )


class ConfigError(ImageAnalyzerError):
    """Raised when configuration is invalid or missing."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Configuration error: {message}",
            ErrorCode.CONFIG_ERROR,
            [
                "Check your config file at ~/.imageanalyzer/config.yaml",
                "Ensure required fields are present",
                "Set the IMAGE_ANALYZER_API_KEY environment variable",
                "Run with --help to see configuration options"
            ]
        )


class NetworkError(ImageAnalyzerError):
    """Raised when network communication fails."""
    
    def __init__(self, message: str):
        super().__init__(
            f"Network error: {message}",
            ErrorCode.NETWORK_ERROR,
            [
                "Check your internet connection",
                "Verify firewall settings allow outbound connections",
                "Try again in a few moments"
            ]
        )


def handle_error(error: Exception, verbose: bool = False) -> int:
    """
    Handle errors and format them for user display.
    
    Args:
        error: The exception to handle
        verbose: Whether to show detailed error information
        
    Returns:
        Exit code for the application
    """
    if isinstance(error, ImageAnalyzerError):
        print(f"\n❌ Error: {error.message}\n")
        
        if error.suggestions:
            print("💡 Suggestions:")
            for suggestion in error.suggestions:
                print(f"  • {suggestion}")
            print()
        
        return error.code.value
    else:
        print(f"\n❌ Unexpected error: {str(error)}\n")
        
        if verbose:
            import traceback
            print("Traceback:")
            traceback.print_exc()
            print()
        
        return ErrorCode.GENERAL_ERROR.value


def sanitize_api_key(key: str) -> str:
    """
    Sanitize API key for safe logging.
    
    Args:
        key: The API key to sanitize
        
    Returns:
        Sanitized key showing only first and last 4 characters
    """
    if not key or len(key) <= 8:
        return "****"
    return f"{key[:4]}...{key[-4:]}"
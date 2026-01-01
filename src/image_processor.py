"""Image processing module for loading, validating, and encoding images."""

from pathlib import Path
from PIL import Image
import base64
import io
from typing import Tuple, Dict, Any

from src.error_handler import FileNotFoundError, InvalidFormatError, FileSizeError


class ImageProcessor:
    """Process images for analysis."""
    
    # Supported image formats (PIL format names)
    SUPPORTED_FORMATS = {'JPEG', 'PNG', 'GIF', 'WEBP', 'BMP', 'TIFF'}
    
    # Format to MIME type mapping
    MIME_TYPES = {
        'JPEG': 'image/jpeg',
        'PNG': 'image/png',
        'GIF': 'image/gif',
        'WEBP': 'image/webp',
        'BMP': 'image/bmp',
        'TIFF': 'image/tiff'
    }
    
    def __init__(self, max_file_size_mb: int = 10, max_dimensions: int = 4096):
        """
        Initialize image processor.
        
        Args:
            max_file_size_mb: Maximum file size in megabytes
            max_dimensions: Maximum width or height in pixels
        """
        self.max_file_size = max_file_size_mb * 1024 * 1024  # Convert to bytes
        self.max_dimensions = max_dimensions
    
    def load_and_encode(self, filepath: str) -> Tuple[str, str, Dict[str, Any]]:
        """
        Load image, validate, and return base64 encoding with metadata.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Tuple of (base64_data, mime_type, metadata)
            
        Raises:
            FileNotFoundError: If file doesn't exist
            InvalidFormatError: If format is not supported
            FileSizeError: If file is too large
            ValueError: If image dimensions are invalid
        """
        path = Path(filepath)
        
        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(str(path))
        
        if not path.is_file():
            raise FileNotFoundError(f"Path is not a file: {path}")
        
        # Check file size
        file_size = path.stat().st_size
        file_size_mb = file_size / (1024 * 1024)
        
        if file_size > self.max_file_size:
            raise FileSizeError(file_size_mb, self.max_file_size // (1024 * 1024))
        
        # Load and validate image
        try:
            with Image.open(path) as img:
                # Check format
                if img.format not in self.SUPPORTED_FORMATS:
                    supported = [fmt.lower() for fmt in self.SUPPORTED_FORMATS]
                    raise InvalidFormatError(
                        img.format or "unknown",
                        supported
                    )
                
                # Check dimensions
                if img.width > self.max_dimensions or img.height > self.max_dimensions:
                    raise ValueError(
                        f"Image dimensions ({img.width}x{img.height}) exceed "
                        f"maximum ({self.max_dimensions}x{self.max_dimensions})"
                    )
                
                # Minimum dimensions check
                if img.width < 32 or img.height < 32:
                    raise ValueError(
                        f"Image dimensions ({img.width}x{img.height}) are too small "
                        "(minimum 32x32)"
                    )
                
                # Get metadata before conversion
                metadata = {
                    "filename": path.name,
                    "format": img.format,
                    "dimensions": {
                        "width": img.width,
                        "height": img.height
                    },
                    "file_size": file_size,
                    "mode": img.mode
                }
                
                # Get MIME type
                mime_type = self.MIME_TYPES.get(img.format, 'image/jpeg')
                
                # Convert to RGB if needed (for formats that support transparency)
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Create white background
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = background
                elif img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                
                # Encode to base64
                base64_data = self._encode_to_base64(img, img.format)
                
                return base64_data, mime_type, metadata
                
        except (IOError, OSError) as e:
            raise InvalidFormatError("unknown", list(self.SUPPORTED_FORMATS))
    
    def _encode_to_base64(self, img: Image.Image, format_name: str) -> str:
        """
        Encode PIL Image to base64 string.
        
        Args:
            img: PIL Image object
            format_name: Original format name
            
        Returns:
            Base64-encoded string
        """
        buffer = io.BytesIO()
        
        # Use JPEG for most formats to reduce size
        # Keep PNG for images that were originally PNG (for quality)
        save_format = 'PNG' if format_name == 'PNG' else 'JPEG'
        
        # Save with optimization
        if save_format == 'JPEG':
            img.save(buffer, format=save_format, quality=85, optimize=True)
        else:
            img.save(buffer, format=save_format, optimize=True)
        
        # Encode to base64
        base64_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return base64_data
    
    def get_image_info(self, filepath: str) -> Dict[str, Any]:
        """
        Get basic image information without full processing.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            Dictionary with image metadata
        """
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(str(path))
        
        file_size = path.stat().st_size
        
        with Image.open(path) as img:
            return {
                "filename": path.name,
                "format": img.format,
                "dimensions": {
                    "width": img.width,
                    "height": img.height
                },
                "file_size": file_size,
                "file_size_mb": file_size / (1024 * 1024),
                "mode": img.mode
            }
    
    @staticmethod
    def validate_format(filepath: str) -> bool:
        """
        Check if file format is supported without loading full image.
        
        Args:
            filepath: Path to the image file
            
        Returns:
            True if format is supported
        """
        try:
            with Image.open(filepath) as img:
                return img.format in ImageProcessor.SUPPORTED_FORMATS
        except:
            return False
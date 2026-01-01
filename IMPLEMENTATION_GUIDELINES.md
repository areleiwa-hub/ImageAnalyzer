# Image Analyzer - Implementation Guidelines

## Overview

This document provides implementation guidance for developers building the Image Analyzer tool according to the technical specification.

---

## Development Setup

### Environment Setup

```bash
# Create project directory
mkdir -p ImageAnalyzer
cd ImageAnalyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Create project structure
mkdir -p src/image_analyzer/{cli,core,api,config,output,utils}
mkdir -p tests/{unit,integration,fixtures}
mkdir -p docs examples

# Initialize git
git init
```

### Initial Dependencies

**requirements.txt:**
```txt
requests>=2.31.0
Pillow>=10.0.0
python-dotenv>=1.0.0
colorama>=0.4.6
rich>=13.0.0
pydantic>=2.0.0
```

**requirements-dev.txt:**
```txt
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-mock>=3.11.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.5.0
pre-commit>=3.3.0
```

---

## Key Implementation Patterns

### 1. Configuration Management Pattern

**config_manager.py Implementation:**

```python
from pathlib import Path
from typing import Optional, Dict, Any
import json
import os
from dataclasses import dataclass

@dataclass
class APIConfig:
    base_url: str
    api_key: str
    timeout: int = 60
    max_retries: int = 3

@dataclass
class ImageConfig:
    max_file_size_mb: int = 10
    max_dimensions: int = 4096
    supported_formats: list = None

class ConfigManager:
    DEFAULT_CONFIG_PATH = Path.home() / ".imageanalyzer" / "config.json"
    
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or self.DEFAULT_CONFIG_PATH
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        # Priority: Environment variables > Config file > Defaults
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                config = json.load(f)
        else:
            config = self._get_default_config()
        
        # Override with environment variables
        if api_key := os.getenv('IMAGE_ANALYZER_API_KEY'):
            config['api']['api_key'] = api_key
        if base_url := os.getenv('IMAGE_ANALYZER_BASE_URL'):
            config['api']['base_url'] = base_url
        
        return config
    
    def _get_default_config(self) -> Dict[str, Any]:
        return {
            "api": {
                "base_url": "https://servicesessentials.ibm.com/apis/v3",
                "api_key": "",
                "timeout": 60,
                "max_retries": 3
            },
            "image": {
                "max_file_size_mb": 10,
                "max_dimensions": 4096,
                "supported_formats": ["jpg", "jpeg", "png", "gif", "webp"]
            }
        }
```

### 2. Error Handling Pattern

**error_handler.py Implementation:**

```python
from typing import Optional
from enum import Enum

class ErrorCode(Enum):
    FILE_NOT_FOUND = 3
    INVALID_FORMAT = 4
    API_ERROR = 5
    CONFIG_ERROR = 6
    NETWORK_ERROR = 7

class ImageAnalyzerError(Exception):
    """Base exception for all analyzer errors"""
    def __init__(self, message: str, code: ErrorCode, suggestions: Optional[list] = None):
        self.message = message
        self.code = code
        self.suggestions = suggestions or []
        super().__init__(self.message)

class FileNotFoundError(ImageAnalyzerError):
    def __init__(self, filepath: str):
        super().__init__(
            f"Image file not found at path '{filepath}'",
            ErrorCode.FILE_NOT_FOUND,
            [
                "Check that the file path is correct",
                "Verify the file exists and is accessible",
                "Use absolute path if relative path fails"
            ]
        )

def handle_error(error: Exception, verbose: bool = False) -> int:
    """Central error handler that formats errors and returns exit codes"""
    if isinstance(error, ImageAnalyzerError):
        print(f"\n❌ Error: {error.message}\n")
        if error.suggestions:
            print("Suggestions:")
            for suggestion in error.suggestions:
                print(f"  • {suggestion}")
        return error.code.value
    else:
        print(f"\n❌ Unexpected error: {str(error)}")
        if verbose:
            import traceback
            traceback.print_exc()
        return 1
```

### 3. API Client Pattern

**client.py Implementation:**

```python
import requests
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class APIResponse:
    success: bool
     Optional[Dict[str, Any]]
    error: Optional[str]
    status_code: int

class APIClient:
    def __init__(self, base_url: str, api_key: str, timeout: int = 60):
        self.base_url = base_url
        self.api_key = api_key
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
    
    def analyze_image(self, image_base64: str, prompt: str) -> APIResponse:
        """Send image analysis request with retry logic"""
        payload = self._build_request_payload(image_base64, prompt)
        
        for attempt in range(3):
            try:
                response = self.session.post(
                    f"{self.base_url}/messages",
                    json=payload,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    return APIResponse(
                        success=True,
                        data=response.json(),
                        error=None,
                        status_code=200
                    )
                elif response.status_code in [429, 500, 503]:
                    # Retryable errors
                    if attempt < 2:
                        delay = min(2 ** attempt, 30)
                        time.sleep(delay)
                        continue
                
                return APIResponse(
                    success=False,
                    data=None,
                    error=f"API error: {response.status_code}",
                    status_code=response.status_code
                )
                
            except requests.Timeout:
                if attempt < 2:
                    continue
                return APIResponse(
                    success=False,
                    data=None,
                    error="Request timeout",
                    status_code=0
                )
    
    def _build_request_payload(self, image_base64: str, prompt: str) -> Dict:
        return {
            "model": "anthropic.claude-sonnet-4",
            "messages": [{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": image_base64
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }],
            "max_tokens": 2048
        }
```

### 4. Image Processing Pattern

**image_processor.py Implementation:**

```python
from pathlib import Path
from PIL import Image
import base64
from typing import Tuple, Dict

class ImageProcessor:
    SUPPORTED_FORMATS = {'JPEG', 'PNG', 'GIF', 'WEBP', 'BMP', 'TIFF'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    def load_and_encode(self, filepath: str) -> Tuple[str, Dict]:
        """Load image, validate, and return base64 encoding with metadata"""
        path = Path(filepath)
        
        # Validate file exists
        if not path.exists():
            raise FileNotFoundError(str(path))
        
        # Check file size
        file_size = path.stat().st_size
        if file_size > self.MAX_FILE_SIZE:
            raise ValueError(f"File size ({file_size/1024/1024:.1f}MB) exceeds limit")
        
        # Load and validate image
        with Image.open(path) as img:
            # Check format
            if img.format not in self.SUPPORTED_FORMATS:
                raise ValueError(f"Unsupported format: {img.format}")
            
            # Get metadata
            metadata = {
                "filename": path.name,
                "format": img.format,
                "dimensions": {"width": img.width, "height": img.height},
                "file_size": file_size,
                "mode": img.mode
            }
            
            # Convert to RGB if needed
            if img.mode not in ('RGB', 'RGBA'):
                img = img.convert('RGB')
            
            # Encode to base64
            import io
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG')
            base64_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return base64_data, metadata
```

---

## Testing Guidelines

### Unit Test Structure

```python
# tests/unit/test_image_processor.py
import pytest
from pathlib import Path
from image_analyzer.core.image_processor import ImageProcessor

class TestImageProcessor:
    @pytest.fixture
    def processor(self):
        return ImageProcessor()
    
    @pytest.fixture
    def sample_image(self, tmp_path):
        """Create a temporary test image"""
        from PIL import Image
        img_path = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(img_path)
        return img_path
    
    def test_load_valid_image(self, processor, sample_image):
        base64_data, metadata = processor.load_and_encode(str(sample_image))
        
        assert base64_data is not None
        assert len(base64_data) > 0
        assert metadata['format'] == 'JPEG'
        assert metadata['dimensions']['width'] == 100
    
    def test_file_not_found(self, processor):
        with pytest.raises(FileNotFoundError):
            processor.load_and_encode('/nonexistent/file.jpg')
    
    def test_unsupported_format(self, processor, tmp_path):
        # Test with invalid file
        invalid_file = tmp_path / "test.xyz"
        invalid_file.write_text("not an image")
        
        with pytest.raises(ValueError, match="Unsupported format"):
            processor.load_and_encode(str(invalid_file))
```

### Integration Test Pattern

```python
# tests/integration/test_end_to_end.py
import pytest
from unittest.mock import Mock, patch
from image_analyzer.main import main

class TestEndToEnd:
    @pytest.fixture
    def mock_api_response(self):
        return {
            "content": [{
                "type": "text",
                "text": "This is a test image analysis..."
            }]
        }
    
    @patch('image_analyzer.api.client.APIClient.analyze_image')
    def test_full_analysis_workflow(self, mock_analyze, sample_image, mock_api_response, capsys):
        mock_analyze.return_value = Mock(
            success=True,
            data=mock_api_response,
            status_code=200
        )
        
        # Run the main function
        exit_code = main(['--format', 'text', str(sample_image)])
        
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "IMAGE ANALYSIS REPORT" in captured.out
```

---

## Best Practices

### Code Style

1. **Type Hints:** Use type hints for all function signatures
2. **Docstrings:** Document all public functions and classes
3. **Constants:** Define constants at module level in UPPER_CASE
4. **Error Messages:** Make error messages actionable and user-friendly

### Security

1. **API Keys:** Never log or print full API keys
2. **File Permissions:** Set restrictive permissions on config files
3. **Input Validation:** Validate all user inputs before processing

### Performance

1. **Lazy Loading:** Load heavy dependencies only when needed
2. **Streaming:** Use streaming for large files when possible
3. **Caching:** Consider caching configuration and metadata

### User Experience

1. **Progress Indicators:** Show progress for long operations
2. **Error Recovery:** Provide clear recovery steps in error messages
3. **Defaults:** Choose sensible defaults to minimize required arguments

---

## Common Pitfalls to Avoid

1. **Don't** assume image format from file extension alone
2. **Don't** load entire large files into memory unnecessarily
3. **Don't** ignore API rate limits - implement proper retry logic
4. **Don't** expose sensitive data in logs or error messages
5. **Don't** use synchronous blocking calls without timeouts

---

## Deployment Checklist

- [ ] All tests passing
- [ ] Code coverage > 80%
- [ ] Linting passes (flake8, black)
- [ ] Type checking passes (mypy)
- [ ] Documentation complete
- [ ] Example usage tested
- [ ] README includes installation instructions
- [ ] API keys sanitized in all logs
- [ ] Error messages are user-friendly
- [ ] CLI help text is clear and comprehensive
# Image Analyzer Tool - Technical Specification (Part 2)

## API Integration Strategy

### IBM Services Essentials Integration

**Endpoint Configuration:**
- **Base URL:** `https://servicesessentials.ibm.com/apis/v3`
- **Authentication Method:** API Key in request headers
- **API Key Format:** `7:xxx:96ca8495-9263-4979-8c45-959b782f687e:c7a8aa78-dc6b-4577-9d88-7773500d5222:a8a643b2-e285-49fa-bd97-f13592f734fd`

### Request Flow

```
1. Load and validate image file
2. Convert image to base64 encoding
3. Build request payload with image and prompt
4. Add authentication headers
5. Send POST request to API endpoint
6. Handle response or errors
7. Parse and structure response data
```

### Authentication Headers

```python
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}
```

### Request Payload Structure

```json
{
  "model": "anthropic.claude-sonnet-4",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "image",
          "source": {
            "type": "base64",
            "media_type": "image/jpeg",
            "data": "<base64_string>"
          }
        },
        {
          "type": "text",
          "text": "<analysis_prompt>"
        }
      ]
    }
  ],
  "max_tokens": 2048,
  "temperature": 0.7
}
```

### Response Handling

**Success Response (200 OK):**
```json
{
  "id": "msg_abc123",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "<analysis_results>"
    }
  ],
  "model": "anthropic.claude-sonnet-4",
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 1234,
    "output_tokens": 567
  }
}
```

### Error Response Handling

| HTTP Code | Error Type | Handling Strategy |
|-----------|-----------|-------------------|
| 400 | Bad Request | Validate request format, check image encoding |
| 401 | Unauthorized | Verify API key, check authentication |
| 403 | Forbidden | Check API permissions and quota |
| 404 | Not Found | Verify endpoint URL |
| 413 | Payload Too Large | Check image size, compress if needed |
| 429 | Rate Limited | Implement exponential backoff, retry |
| 500 | Server Error | Retry with backoff, log error |
| 503 | Service Unavailable | Wait and retry, inform user |

### Retry Strategy

**Exponential Backoff Implementation:**
```python
max_retries = 3
base_delay = 1  # second
max_delay = 30  # seconds

for attempt in range(max_retries):
    try:
        response = send_request()
        return response
    except RetryableError as e:
        if attempt == max_retries - 1:
            raise
        delay = min(base_delay * (2 ** attempt), max_delay)
        time.sleep(delay)
```

**Retryable Errors:**
- Network timeouts
- 429 (Rate Limited)
- 500 (Internal Server Error)
- 503 (Service Unavailable)

**Non-Retryable Errors:**
- 400 (Bad Request)
- 401 (Unauthorized)
- 403 (Forbidden)
- 404 (Not Found)

---

## Technical Stack

### Core Dependencies

**Python Version:**
- Python 3.9 or higher (recommended: 3.11+)

**Required Libraries:**

| Library | Version | Purpose |
|---------|---------|---------|
| `requests` | >=2.31.0 | HTTP client for API calls |
| `Pillow` | >=10.0.0 | Image processing and validation |
| `python-dotenv` | >=1.0.0 | Environment variable management |
| `colorama` | >=0.4.6 | Colored terminal output |
| `rich` | >=13.0.0 | Beautiful terminal formatting |
| `pydantic` | >=2.0.0 | Data validation and settings |

**Development Dependencies:**

| Library | Version | Purpose |
|---------|---------|---------|
| `pytest` | >=7.4.0 | Testing framework |
| `pytest-cov` | >=4.1.0 | Code coverage reporting |
| `pytest-mock` | >=3.11.0 | Mocking for tests |
| `black` | >=23.0.0 | Code formatting |
| `flake8` | >=6.0.0 | Code linting |
| `mypy` | >=1.5.0 | Type checking |
| `pre-commit` | >=3.3.0 | Git hooks for code quality |

### Project Structure

```
ImageAnalyzer/
├── README.md
├── TECHNICAL_SPECIFICATION.md
├── requirements.txt
├── requirements-dev.txt
├── setup.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── src/
│   └── image_analyzer/
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py
│       ├── cli/
│       │   ├── __init__.py
│       │   └── argument_parser.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── image_processor.py
│       │   ├── prompt_builder.py
│       │   ├── response_processor.py
│       │   └── error_handler.py
│       ├── api/
│       │   ├── __init__.py
│       │   └── client.py
│       ├── config/
│       │   ├── __init__.py
│       │   └── config_manager.py
│       ├── output/
│       │   ├── __init__.py
│       │   └── formatter.py
│       └── utils/
│           ├── __init__.py
│           └── logger.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── unit/
│   │   ├── test_image_processor.py
│   │   ├── test_api_client.py
│   │   ├── test_response_processor.py
│   │   └── test_formatter.py
│   ├── integration/
│   │   └── test_end_to_end.py
│   └── fixtures/
│       ├── sample_images/
│       └── mock_responses/
├── docs/
│   ├── installation.md
│   ├── usage.md
│   └── api_reference.md
├── examples/
│   ├── basic_usage.py
│   └── batch_analysis.py
└── Framework/
    └── images.jpeg
```

---

## Error Handling Strategy (Continued)

### Graceful Degradation

**Partial Analysis:**
- If API returns incomplete data, provide what's available
- Mark missing sections clearly in output
- Log warnings for incomplete analysis

**Fallback Behavior:**
- If vision analysis fails, provide basic image metadata
- Suggest manual review or retry
- Cache partial results for retry attempts

---

## Security Considerations

### API Key Management

**Best Practices:**
1. Store API keys in environment variables or secure config files
2. Never commit API keys to version control
3. Use file permissions to protect config files (chmod 600)
4. Rotate API keys regularly

**Configuration File Security:**
```bash
# Set secure permissions
chmod 600 ~/.imageanalyzer/config.json

# .gitignore should include
config.json
.env
*.log
```

### Data Privacy

**Image Handling:**
- Images are sent to IBM/Anthropic servers for analysis
- No local storage of images except temporary processing
- Users should be aware images are processed by third-party API
- Consider adding privacy warning for sensitive images

**Logging:**
- Sanitize API keys in logs (show only first/last 4 chars)
- Avoid logging sensitive image content
- Implement log rotation to prevent disk space issues

**Example Sanitized Logging:**
```python
def sanitize_api_key(key: str) -> str:
    if len(key) <= 8:
        return "****"
    return f"{key[:4]}...{key[-4:]}"
```

---

## Usage Examples

### Basic Usage

**Analyze an image with default settings:**
```bash
image-analyzer path/to/image.jpg
```

**JSON output:**
```bash
image-analyzer path/to/image.jpg --format json
```

**Save to file:**
```bash
image-analyzer path/to/image.jpg --output analysis.json --format json
```

### Focused Analysis

**Object detection only:**
```bash
image-analyzer photo.jpg --analysis-type objects
```

**Text extraction (OCR):**
```bash
image-analyzer document.jpg --analysis-type text
```

**Color analysis:**
```bash
image-analyzer artwork.png --analysis-type colors
```

### Advanced Usage

**Verbose mode with custom config:**
```bash
image-analyzer image.jpg --verbose --config /path/to/config.json
```

**Batch processing script:**
```bash
for img in images/*.jpg; do
    image-analyzer "$img" --format json --output "results/$(basename "$img" .jpg).json"
done
```

### Python API Usage

```python
from image_analyzer import ImageAnalyzer

# Initialize analyzer
analyzer = ImageAnalyzer(api_key="your-api-key")

# Analyze image
result = analyzer.analyze("path/to/image.jpg", analysis_type="full")

# Access results
print(result.scene_description)
print(result.objects)
print(result.colors)

# Save as JSON
result.save_json("output.json")
```

---

## Testing Strategy

### Unit Tests

**Test Coverage Goals:**
- Minimum 80% code coverage
- 100% coverage for critical paths (API client, error handling)

**Key Test Areas:**

1. **Image Processor Tests** (`test_image_processor.py`)
   - Valid image loading
   - Invalid format rejection
   - File size validation
   - Dimension checks
   - Base64 encoding accuracy

2. **API Client Tests** (`test_api_client.py`)
   - Request building
   - Authentication headers
   - Response parsing
   - Error handling
   - Retry logic
   - Mock API responses

3. **Response Processor Tests** (`test_response_processor.py`)
   - Data extraction
   - Structure validation
   - Edge cases (missing fields)
   - Confidence score calculation

4. **Formatter Tests** (`test_formatter.py`)
   - JSON formatting
   - Text formatting
   - Output file writing
   - Character encoding

### Integration Tests

**End-to-End Tests** (`test_end_to_end.py`)
- Complete workflow: CLI → API → Output
- Mock API server for consistent testing
- Test with sample images
- Verify output formats

**Test Fixtures:**
```
tests/fixtures/
├── sample_images/
│   ├── valid_jpeg.jpg
│   ├── valid_png.png
│   ├── invalid_format.xyz
│   ├── oversized.jpg (>10MB)
│   └── tiny.jpg (<32x32)
└── mock_responses/
    ├── success_response.json
    ├── error_401.json
    ├── error_429.json
    └── partial_response.json
```

### Test Execution

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=image_analyzer --cov-report=html

# Run specific test file
pytest tests/unit/test_api_client.py

# Run with verbose output
pytest -v

# Run integration tests only
pytest tests/integration/
```

### Continuous Integration

**GitHub Actions Workflow:**
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.9, 3.10, 3.11, 3.12]
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        pip install -e .
        pip install -r requirements-dev.txt
    - name: Run tests
      run: pytest --cov=image_analyzer
    - name: Run linters
      run: |
        black --check .
        flake8 .
        mypy src/
```

---

## Implementation Roadmap

### Phase 1: Core Infrastructure (Week 1)

**Goals:**
- Set up project structure
- Implement configuration management
- Create basic CLI framework
- Set up logging system

**Deliverables:**
- [ ] Project skeleton with proper directory structure
- [ ] Configuration file handling
- [ ] Command-line argument parsing
- [ ] Logging infrastructure
- [ ] Basic error handling framework

### Phase 2: Image Processing (Week 1-2)

**Goals:**
- Implement image loading and validation
- Add base64 encoding
- Create image metadata extraction

**Deliverables:**
- [ ] Image processor module
- [ ] Format validation
- [ ] Size and dimension checks
- [ ] Base64 conversion
- [ ] Unit tests for image processing

### Phase 3: API Integration (Week 2)

**Goals:**
- Implement API client
- Add authentication
- Create request/response handling
- Implement retry logic

**Deliverables:**
- [ ] API client module
- [ ] Request builder
- [ ] Response parser
- [ ] Error handling for API calls
- [ ] Retry mechanism with exponential backoff
- [ ] Unit tests with mocked API

### Phase 4: Analysis & Processing (Week 2-3)

**Goals:**
- Build prompt templates
- Implement response processing
- Structure analysis data

**Deliverables:**
- [ ] Prompt builder for different analysis types
- [ ] Response processor
- [ ] Data structure definitions
- [ ] Confidence score calculations
- [ ] Unit tests for processing logic

### Phase 5: Output Formatting (Week 3)

**Goals:**
- Implement JSON formatter
- Create text formatter with beautiful output
- Add file output capabilities

**Deliverables:**
- [ ] JSON output formatter
- [ ] Human-readable text formatter
- [ ] File writing functionality
- [ ] Output validation
- [ ] Formatter unit tests

### Phase 6: Integration & Testing (Week 3-4)

**Goals:**
- End-to-end integration
- Comprehensive testing
- Bug fixes

**Deliverables:**
- [ ] Integration tests
- [ ] End-to-end workflow tests
- [ ] Edge case handling
- [ ] Performance testing
- [ ] Bug fixes and refinements

### Phase 7: Documentation & Polish (Week 4)

**Goals:**
- Complete documentation
- Add usage examples
- Create user guides
- Polish CLI experience

**Deliverables:**
- [ ] README with installation instructions
- [ ] Usage documentation
- [ ] API reference
- [ ] Example scripts
- [ ] Error message improvements

### Phase 8: Release Preparation (Week 4)

**Goals:**
- Package for distribution
- Set up CI/CD
- Create release

**Deliverables:**
- [ ] Package configuration (setup.py, pyproject.toml)
- [ ] CI/CD pipeline
- [ ] Version 1.0.0
# Image Analyzer Tool - Architecture Summary

## Executive Summary

The Image Analyzer is a Python-based CLI tool that uses Claude's vision capabilities through IBM Services Essentials API to provide comprehensive image analysis. This document provides a high-level overview of the architectural decisions and design.

---

## Key Architectural Decisions

### 1. **Modular Architecture**
- **Rationale**: Separation of concerns enables independent testing, maintenance, and future enhancements
- **Implementation**: 10 distinct modules (CLI, Image Processor, API Client, etc.)
- **Benefits**: Easy to extend, test, and maintain

### 2. **Configuration Flexibility**
- **Rationale**: Users need different ways to provide credentials and settings
- **Implementation**: Three-tier config (defaults → config file → environment variables)
- **Benefits**: Secure credential management, easy deployment

### 3. **Dual Output Formats**
- **Rationale**: Different use cases require different output formats
- **Implementation**: JSON for programmatic use, formatted text for human readability
- **Benefits**: Supports both automation and manual analysis workflows

### 4. **Robust Error Handling**
- **Rationale**: Users need clear, actionable error messages
- **Implementation**: Custom exception hierarchy with user-friendly messages and suggestions
- **Benefits**: Better user experience, easier debugging

### 5. **API Integration with Retry Logic**
- **Rationale**: Network calls can fail; graceful handling is essential
- **Implementation**: Exponential backoff with configurable retry attempts
- **Benefits**: Reliable operation despite transient failures

---

## System Components

```mermaid
graph TD
    A[CLI Entry Point] --> B[Argument Parser]
    B --> C[Image Processor]
    C --> D[API Client]
    D --> E[IBM Services API]
    E --> F[Response Processor]
    F --> G[Output Formatter]
    G --> H[Console/File Output]
    
    I[Config Manager] -.-> A
    I -.-> D
    J[Error Handler] -.-> A
    J -.-> C
    J -.-> D
    K[Logger] -.-> A
    K -.-> C
    K -.-> D
```

### Core Components (10 modules)

1. **CLI Entry Point** - Application orchestration
2. **Argument Parser** - Command-line interface
3. **Image Processor** - Image loading, validation, encoding
4. **API Client** - HTTP communication with retry logic
5. **Prompt Builder** - Analysis prompt generation
6. **Response Processor** - API response parsing and structuring
7. **Output Formatter** - JSON and text formatting
8. **Config Manager** - Configuration handling
9. **Error Handler** - Centralized error management
10. **Logger** - Application-wide logging

---

## Data Flow

```
User Input (image path + flags)
         ↓
   Validate Arguments
         ↓
   Load & Validate Image
         ↓
   Encode to Base64
         ↓
   Build API Request (image + prompt)
         ↓
   Send to IBM Services API
         ↓
   Receive Analysis Response
         ↓
   Parse & Structure Data
         ↓
   Format Output (JSON or Text)
         ↓
   Display/Save Results
```

---

## Technical Stack Summary

| Category | Technology | Purpose |
|----------|-----------|---------|
| Language | Python 3.9+ | Core implementation |
| HTTP Client | requests | API communication |
| Image Processing | Pillow | Image validation & encoding |
| CLI Framework | argparse | Command-line interface |
| Output Formatting | rich | Beautiful terminal output |
| Data Validation | pydantic | Type validation |
| Testing | pytest | Unit & integration tests |
| Code Quality | black, flake8, mypy | Linting & formatting |

---

## API Integration Strategy

### IBM Services Essentials API
- **Endpoint**: `https://servicesessentials.ibm.com/apis/v3`
- **Model**: Claude Sonnet 4
- **Authentication**: Bearer token (API key)
- **Request Format**: JSON with base64-encoded image
- **Response Format**: JSON with analysis text

### Request Structure
```json
{
  "model": "anthropic.claude-sonnet-4",
  "messages": [{
    "role": "user",
    "content": [
      {"type": "image", "source": {"type": "base64", "data": "..."}},
      {"type": "text", "text": "Analysis prompt"}
    ]
  }],
  "max_tokens": 2048
}
```

### Error Handling
- **Retryable**: 429, 500, 503, Timeouts
- **Non-retryable**: 400, 401, 403, 404
- **Strategy**: Exponential backoff (max 3 attempts)

---

## Analysis Capabilities

### Full Analysis Includes:
1. **Scene Description** - Overall context and setting
2. **Object Detection** - All significant objects with positions
3. **Text Extraction** - OCR for visible text
4. **Color Analysis** - Dominant colors, palette, mood
5. **Composition** - Visual structure and framing
6. **Technical Details** - Quality, lighting, focus
7. **Interpretation** - Context and purpose

### Focused Analysis Types:
- **objects** - Object detection only
- **text** - OCR/text extraction only
- **colors** - Color analysis only
- **scene** - Scene understanding only
- **full** - Complete analysis (default)

---

## Input/Output Specifications

### Input Requirements
- **Formats**: JPEG, PNG, GIF, WebP, BMP, TIFF
- **Max Size**: 10 MB
- **Max Dimensions**: 4096 x 4096 px
- **Min Dimensions**: 32 x 32 px

### Output Formats

**JSON**: Structured data for programmatic use
```json
{
  "status": "success",
  "image_info": {...},
  "analysis": {
    "scene_description": "...",
    "objects": [...],
    "colors": {...}
  }
}
```

**Text**: Human-readable formatted report with sections, borders, and clear organization

---

## Security Considerations

1. **API Key Protection**
   - Never log full API keys
   - Store in config file with restricted permissions (chmod 600)
   - Support environment variables for CI/CD

2. **Data Privacy**
   - Images sent to third-party API (IBM/Anthropic)
   - No local caching of images
   - Users should be aware of data handling

3. **Input Validation**
   - Validate all file paths and formats
   - Limit file sizes to prevent abuse
   - Sanitize user inputs

---

## Error Handling Philosophy

### User-Centric Approach
- Clear, actionable error messages
- Provide specific suggestions for resolution
- Distinguish between user errors and system errors

### Example Error Message
```
❌ Error: Image file size (15.2 MB) exceeds maximum limit (10 MB)

Suggestions:
  • Compress the image using image editing software
  • Reduce image dimensions
  • Convert to a more efficient format (e.g., JPEG)
```

---

## Implementation Phases (8 Weeks)

1. **Week 1**: Core infrastructure, configuration, CLI framework
2. **Week 1-2**: Image processing and validation
3. **Week 2**: API client with retry logic
4. **Week 2-3**: Prompt building and response processing
5. **Week 3**: Output formatting (JSON and text)
6. **Week 3-4**: Integration testing and bug fixes
7. **Week 4**: Documentation and examples
8. **Week 4**: Packaging and release preparation

---

## Key Design Patterns Used

1. **Factory Pattern** - Prompt builder for different analysis types
2. **Strategy Pattern** - Output formatters (JSON vs Text)
3. **Singleton Pattern** - Configuration manager
4. **Decorator Pattern** - Retry logic for API calls
5. **Template Method** - Base error handler with specific implementations

---

## Testing Strategy

### Coverage Goals
- **Minimum**: 80% code coverage
- **Critical Paths**: 100% (API client, error handling)

### Test Types
1. **Unit Tests**: Individual component functionality
2. **Integration Tests**: End-to-end workflows
3. **Mock Tests**: API responses and error scenarios
4. **Fixture Tests**: Sample images and expected outputs

---

## Performance Considerations

1. **Image Processing**: Efficient base64 encoding
2. **API Calls**: Configurable timeouts and retry limits
3. **Memory Usage**: Stream large files when possible
4. **Response Time**: Typical analysis: 2-5 seconds

---

## Future Enhancement Opportunities

1. **Batch Processing**: Analyze multiple images in sequence
2. **Caching**: Cache recent analyses to reduce API calls
3. **Web Interface**: Optional web UI for easier use
4. **Plugins**: Extensible analysis types
5. **Local Models**: Option to use local vision models
6. **Comparison Mode**: Compare multiple images
7. **Export Formats**: PDF, HTML reports

---

## Success Criteria

✅ **Architecture Complete When:**
- All 10 core modules are specified
- API integration strategy is defined
- Error handling covers all scenarios
- Input/output formats are documented
- Testing strategy is comprehensive
- Security considerations are addressed
- Implementation roadmap is clear

**Status**: ✅ All criteria met - Architecture complete and ready for implementation

---

## Quick Reference

**Key Files:**
- [`TECHNICAL_SPECIFICATION.md`](TECHNICAL_SPECIFICATION.md) - Detailed technical design
- [`TECHNICAL_SPECIFICATION_PART2.md`](TECHNICAL_SPECIFICATION_PART2.md) - API, testing, roadmap
- [`IMPLEMENTATION_GUIDELINES.md`](IMPLEMENTATION_GUIDELINES.md) - Developer guide
- [`README.md`](README.md) - Project overview

**Primary Command:**
```bash
image-analyzer <image_path> [--format json|text] [--output <file>] [--analysis-type full|objects|text|colors|scene]
```

**Configuration:**
- Config file: `~/.imageanalyzer/config.json`
- Env var: `IMAGE_ANALYZER_API_KEY`

**Exit Codes:**
- 0: Success
- 2: Invalid arguments
- 3: File not found
- 4: Invalid format
- 5: API error
- 6: Config error
- 7: Network error

---

**Document Version**: 1.0  
**Last Updated**: 2026-01-01  
**Status**: Architecture Complete - Ready for Implementation
# API Configuration Guide

## Overview

The ImageAnalyzer tool supports multiple API endpoints for accessing Claude Vision models:

1. **IBM Services Essentials** (Default) - Enterprise gateway providing access to Claude models
2. **Direct Anthropic API** - Direct connection to Anthropic's API
3. **Custom Proxy/Gateway** - Any custom endpoint that supports Claude's API format

## Configuration Methods

The tool checks for API credentials in the following order (priority):

1. Environment variables
2. Configuration file (`config.yaml`)
3. Default values

## Environment Variables

### API Key (Required)

The tool will check these environment variables in order:

```bash
# Option 1: Tool-specific (recommended)
export IMAGE_ANALYZER_API_KEY="your-api-key"

# Option 2: Standard Anthropic environment variable
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Option 3: Alternative naming
export CLAUDE_API_KEY="your-api-key"
```

### API Base URL (Optional)

```bash
# Option 1: Tool-specific
export IMAGE_ANALYZER_BASE_URL="https://your-endpoint.com/api"

# Option 2: Standard Anthropic environment variable
export ANTHROPIC_BASE_URL="https://api.anthropic.com/v1"
```

## Configuration Examples

### 1. IBM Services Essentials (Default)

This is the same endpoint used by Roo/Cline:

```bash
export IMAGE_ANALYZER_API_KEY="your-ibm-services-key"
# Base URL defaults to: https://servicesessentials.ibm.com/apis/v3
```

Or in `config.yaml`:
```yaml
api:
  base_url: "https://servicesessentials.ibm.com/apis/v3"
  api_key: "your-ibm-services-key"
```

### 2. Direct Anthropic API

```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
export ANTHROPIC_BASE_URL="https://api.anthropic.com/v1"
```

Or in `config.yaml`:
```yaml
api:
  base_url: "https://api.anthropic.com/v1"
  api_key: "sk-ant-your-key-here"
```

### 3. Custom Proxy/Gateway

```bash
export IMAGE_ANALYZER_API_KEY="your-proxy-key"
export IMAGE_ANALYZER_BASE_URL="https://your-proxy.example.com/v1"
```

## API Compatibility

The tool automatically detects the API type and adjusts:

### IBM Services Essentials / Proxy
- Uses `Authorization: Bearer {api_key}` header
- Model: `anthropic.claude-sonnet-4`

### Direct Anthropic API
- Uses `x-api-key: {api_key}` header
- Includes `anthropic-version: 2023-06-01` header
- Model: `claude-3-5-sonnet-20241022`

## Testing Your Configuration

Test if the tool can access the API:

```bash
# Using environment variable
export IMAGE_ANALYZER_API_KEY="your-key"
python analyze_image.py Framework/images.jpeg "Describe this image"

# Or specify config file
python analyze_image.py Framework/images.jpeg "Describe this image" --config /path/to/config.yaml
```

## Sharing Configuration with Roo

Since Roo uses the model `global/anthropic.claude-sonnet-4-5-20250929-v1:0`, it's accessing Claude through IBM Services Essentials. To use the same configuration:

1. The default configuration already points to IBM Services Essentials
2. You just need to set the API key:
   ```bash
   export IMAGE_ANALYZER_API_KEY="your-ibm-services-key"
   ```

## Security Notes

- Never commit API keys to version control
- Use environment variables or secure config files with restricted permissions (600)
- The tool automatically sanitizes API keys in logs
- Consider using a `.env` file (copy from `.env.example`) for local development

## Troubleshooting

### "API key is required" error
Make sure you've set one of: `IMAGE_ANALYZER_API_KEY`, `ANTHROPIC_API_KEY`, or `CLAUDE_API_KEY`

### Connection errors
- Verify the base URL is correct for your endpoint
- Check network connectivity
- Verify API key is valid and not expired

### Model not found errors
- For IBM Services Essentials: ensure your account has access to Claude models
- For direct Anthropic: verify your API key has access to the specified model

## Additional Resources

- [Anthropic API Documentation](https://docs.anthropic.com/claude/reference/getting-started-with-the-api)
- [IBM Services Essentials Documentation](https://servicesessentials.ibm.com/)
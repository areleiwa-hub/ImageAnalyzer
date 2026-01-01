"""API client for communicating with Claude Vision API (via IBM Services Essentials or direct Anthropic API)."""

import requests
import time
from typing import Dict, Any, Optional
from dataclasses import dataclass

from src.error_handler import APIError, NetworkError
from src.logger import Logger


@dataclass
class APIResponse:
    """Container for API response data."""
    success: bool
    data: Optional[Dict[str, Any]]
    error: Optional[str]
    status_code: int


class APIClient:
    """Client for Claude Vision API communication (supports multiple endpoints)."""
    
    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout: int = 60,
        max_retries: int = 3,
        logger: Optional[Logger] = None
    ):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL for API endpoint
            api_key: API authentication key
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            logger: Optional logger instance
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.logger = logger
        
        # Detect API type based on base URL
        self.is_anthropic_direct = 'anthropic.com' in base_url.lower()
        
        # Create session - headers will be set per request to try variations
        self.session = requests.Session()
        self.base_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def analyze_image(
        self,
        image_base64: str,
        prompt: str,
        media_type: str = "image/jpeg"
    ) -> APIResponse:
        """
        Send image analysis request to API with retry logic.
        
        Args:
            image_base64: Base64-encoded image data
            prompt: Analysis prompt text
            media_type: MIME type of the image
            
        Returns:
            APIResponse object with results or error information
        """
        # Try multiple endpoint variations for IBM Services Essentials
        if self.is_anthropic_direct:
            endpoints_to_try = [f"{self.base_url}/messages"]
            model_names = ["claude-3-5-sonnet-20241022"]
            auth_methods = [{"x-api-key": self.api_key, "anthropic-version": "2023-06-01"}]
        else:
            # IBM Services Essentials endpoint variations to try
            endpoints_to_try = [
                f"{self.base_url}/v1/chat/completions",
                f"{self.base_url}/apis/v3/chat/completions",
                f"{self.base_url}/chat/completions",
            ]
            # Try different model identifiers
            model_names = [
                "anthropic.claude-sonnet-4",
                "claude-3-5-sonnet-20241022",
                "anthropic/claude-3-5-sonnet",
            ]
            # Try different authentication methods
            auth_methods = [
                {"x-api-key": self.api_key},  # x-api-key header
                {"Authorization": f"Bearer {self.api_key}"},  # Bearer token
                {"Authorization": self.api_key},  # Direct API key
                {"api-key": self.api_key},  # api-key header
                {"apikey": self.api_key},  # apikey header
            ]
        
        # Try each combination of endpoint, model, and auth method
        last_error = None
        attempt_count = 0
        for endpoint in endpoints_to_try:
            for model_name in model_names:
                for auth_headers in auth_methods:
                    attempt_count += 1
                    payload = self._build_request_payload(image_base64, prompt, media_type, model_name)
                    
                    # Merge base headers with auth headers
                    headers = {**self.base_headers, **auth_headers}
                    
                    if self.logger and attempt_count > 1:
                        auth_type = list(auth_headers.keys())[0]
                        self.logger.info(f"Trying combination {attempt_count}: {endpoint} | model: {payload.get('model')} | auth: {auth_type}")
        
                    if self.logger:
                        from src.error_handler import sanitize_api_key
                        sanitized_key = sanitize_api_key(self.api_key)
                        self.logger.info("=== API REQUEST DEBUG ===")
                        self.logger.info(f"Endpoint: {endpoint}")
                        self.logger.info(f"API Key (masked): {sanitized_key}")
                        self.logger.info(f"Headers: {headers}")
                        self.logger.info(f"Payload model: {payload.get('model')}")
                        self.logger.info(f"Payload structure: messages with {len(payload['messages'])} message(s)")
                        self.logger.info(f"Image media_type: {media_type}")
                        self.logger.info(f"Image data length: {len(image_base64)} chars")
                        self.logger.log_api_request(endpoint, sanitized_key)
                    
                    # Only try once per combination (no retries for 404s)
                    try:
                        response = self.session.post(
                            endpoint,
                            json=payload,
                            headers=headers,
                            timeout=self.timeout
                        )
                    
                        if self.logger:
                            self.logger.log_api_response(response.status_code, response.ok)
                            response_text = response.text[:500] if response.text else ""
                            self.logger.info("=== API RESPONSE DEBUG ===")
                            self.logger.info(f"Status Code: {response.status_code}")
                            self.logger.info(f"Response Headers: {dict(response.headers)}")
                            self.logger.info(f"Response Body (first 500 chars): {response_text}")
                        
                        # Success
                        if response.status_code == 200:
                            response_data = response.json()
                            if self.logger:
                                self.logger.info(f"Response JSON keys: {list(response_data.keys())}")
                                # Check if this is actually a login response
                                if response_data.get('operation') == 'login':
                                    self.logger.warning("⚠️ Received login response (auth failed)")
                                    continue  # Try next combination
                                self.logger.info(f"✅ SUCCESS! Found working configuration:")
                                self.logger.info(f"  Endpoint: {endpoint}")
                                self.logger.info(f"  Model: {payload.get('model')}")
                                self.logger.info(f"  Auth: {list(auth_headers.keys())[0]}")
                            
                            return APIResponse(
                                success=True,
                                data=response_data,
                                error=None,
                                status_code=200
                            )
                    
                        # 404 means wrong endpoint/model, try next one
                        if response.status_code == 404:
                            if self.logger and attempt_count <= 5:  # Only log first few
                                error_detail = self._extract_error_message(response)
                                self.logger.info(f"404: {error_detail}")
                            continue  # Try next combination
                        
                        # Other errors
                        error_message = self._extract_error_message(response)
                        last_error = APIResponse(
                            success=False,
                            data=None,
                            error=error_message,
                            status_code=response.status_code
                        )
                        
                    except requests.Timeout:
                        if self.logger:
                            self.logger.warning(f"Request timeout")
                        last_error = APIResponse(
                            success=False,
                            data=None,
                            error="Request timeout",
                            status_code=0
                        )
                        continue
                    
                    except requests.ConnectionError as e:
                        if self.logger:
                            self.logger.warning(f"Connection error: {str(e)}")
                        last_error = APIResponse(
                            success=False,
                            data=None,
                            error=f"Connection error: {str(e)}",
                            status_code=0
                        )
                        continue
                    
                    except Exception as e:
                        # Unexpected error
                        return APIResponse(
                            success=False,
                            data=None,
                            error=f"Unexpected error: {str(e)}",
                            status_code=0
                        )
        
        # If we've tried all endpoints, return the last error
        if last_error:
            return last_error
        
        # Should not reach here, but just in case
        return APIResponse(
            success=False,
            data=None,
            error="All endpoints failed",
            status_code=0
        )
    
    def _build_request_payload(
        self,
        image_base64: str,
        prompt: str,
        media_type: str,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Build the API request payload.
        
        Args:
            image_base64: Base64-encoded image data
            prompt: Analysis prompt text
            media_type: MIME type of the image
            model_name: Optional model name override
            
        Returns:
            Request payload dictionary
        """
        # Determine model name
        if model_name:
            model = model_name
        elif self.is_anthropic_direct:
            model = "claude-3-5-sonnet-20241022"
        else:
            model = "anthropic.claude-sonnet-4"
        
        # Common payload structure (works for both Anthropic direct and proxied APIs)
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_base64
                            }
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
            "max_tokens": 2048
        }
        
        return payload
    
    def _is_retryable_error(self, status_code: int) -> bool:
        """
        Determine if an HTTP status code indicates a retryable error.
        
        Args:
            status_code: HTTP status code
            
        Returns:
            True if error is retryable
        """
        # Retryable: Rate limit, server errors, service unavailable
        return status_code in [429, 500, 502, 503, 504]
    
    def _calculate_backoff_delay(self, attempt: int) -> float:
        """
        Calculate exponential backoff delay.
        
        Args:
            attempt: Current attempt number (0-indexed)
            
        Returns:
            Delay in seconds
        """
        base_delay = 1.0
        max_delay = 30.0
        delay = min(base_delay * (2 ** attempt), max_delay)
        return delay
    
    def _extract_error_message(self, response: requests.Response) -> str:
        """
        Extract error message from API response.
        
        Args:
            response: HTTP response object
            
        Returns:
            Error message string
        """
        try:
            error_data = response.json()
            if isinstance(error_data, dict):
                # Try common error message fields
                for field in ['error', 'message', 'detail', 'error_message']:
                    if field in error_data:
                        error_val = error_data[field]
                        if isinstance(error_val, str):
                            return error_val
                        elif isinstance(error_val, dict) and 'message' in error_val:
                            return error_val['message']
            return f"API error: {response.status_code}"
        except:
            return f"API error: {response.status_code} - {response.text[:100]}"
    
    def close(self) -> None:
        """Close the session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
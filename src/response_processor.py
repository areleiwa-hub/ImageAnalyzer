"""Response processor for parsing and structuring API responses."""

from typing import Dict, Any, Optional
from datetime import datetime


class ResponseProcessor:
    """Process and structure API responses."""
    
    def __init__(self):
        """Initialize response processor."""
        pass
    
    def process_response(
        self,
        api_response: Dict[str, Any],
        image_metadata: Dict[str, Any],
        analysis_type: str,
        processing_time: float
    ) -> Dict[str, Any]:
        """
        Process API response and create structured output.
        
        Args:
            api_response: Raw API response dictionary
            image_metadata: Image metadata from processor
            analysis_type: Type of analysis performed
            processing_time: Time taken for analysis in seconds
            
        Returns:
            Structured analysis results dictionary
        """
        # Extract analysis text from API response
        analysis_text = self._extract_analysis_text(api_response)
        
        # Create structured output
        result = {
            "status": "success",
            "image_info": self._format_image_info(image_metadata),
            "analysis": {
                "type": analysis_type,
                "content": analysis_text,
                "raw_response": analysis_text  # Keep full text for reference
            },
            "metadata": {
                "model": api_response.get("model", "anthropic.claude-sonnet-4"),
                "analysis_type": analysis_type,
                "processing_time": round(processing_time, 2),
                "analyzed_at": datetime.utcnow().isoformat() + "Z",
                "usage": self._extract_usage(api_response)
            }
        }
        
        return result
    
    def _extract_analysis_text(self, api_response: Dict[str, Any]) -> str:
        """
        Extract analysis text from API response.
        
        Args:
            api_response: Raw API response
            
        Returns:
            Extracted text content
        """
        try:
            # API response structure: {"content": [{"type": "text", "text": "..."}]}
            content = api_response.get("content", [])
            
            if isinstance(content, list) and len(content) > 0:
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        return item.get("text", "")
            
            # Fallback: try to get text directly
            if "text" in api_response:
                return api_response["text"]
            
            return "No analysis text found in response"
            
        except Exception as e:
            return f"Error extracting analysis: {str(e)}"
    
    def _format_image_info(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format image metadata for output.
        
        Args:
            meta Raw image metadata
            
        Returns:
            Formatted image information
        """
        file_size = metadata.get("file_size", 0)
        file_size_mb = file_size / (1024 * 1024)
        
        return {
            "filename": metadata.get("filename", "unknown"),
            "format": metadata.get("format", "unknown"),
            "dimensions": metadata.get("dimensions", {"width": 0, "height": 0}),
            "file_size_bytes": file_size,
            "file_size_mb": round(file_size_mb, 2),
            "mode": metadata.get("mode", "unknown")
        }
    
    def _extract_usage(self, api_response: Dict[str, Any]) -> Optional[Dict[str, int]]:
        """
        Extract token usage information from API response.
        
        Args:
            api_response: Raw API response
            
        Returns:
            Usage statistics or None if not available
        """
        usage = api_response.get("usage", {})
        
        if usage:
            return {
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
                "total_tokens": usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
            }
        
        return None
    
    def create_error_response(
        self,
        error_message: str,
        image_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create structured error response.
        
        Args:
            error_message: Error description
            image_meta Optional image metadata
            
        Returns:
            Structured error response dictionary
        """
        result = {
            "status": "error",
            "error": error_message,
            "analyzed_at": datetime.utcnow().isoformat() + "Z"
        }
        
        if image_metadata:
            result["image_info"] = self._format_image_info(image_metadata)
        
        return result
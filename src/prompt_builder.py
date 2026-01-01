"""Prompt builder for generating analysis prompts based on analysis type."""

from typing import Optional


class PromptBuilder:
    """Build analysis prompts for different analysis types."""
    
    @staticmethod
    def build_prompt(analysis_type: str = "full") -> str:
        """
        Build analysis prompt based on the requested analysis type.
        
        Args:
            analysis_type: Type of analysis ('full', 'objects', 'text', 'colors', 'scene')
            
        Returns:
            Formatted prompt string
        """
        analysis_type = analysis_type.lower()
        
        if analysis_type == "full":
            return PromptBuilder.build_full_analysis_prompt()
        elif analysis_type == "objects":
            return PromptBuilder.build_objects_prompt()
        elif analysis_type == "text":
            return PromptBuilder.build_text_prompt()
        elif analysis_type == "colors":
            return PromptBuilder.build_colors_prompt()
        elif analysis_type == "scene":
            return PromptBuilder.build_scene_prompt()
        else:
            # Default to full analysis
            return PromptBuilder.build_full_analysis_prompt()
    
    @staticmethod
    def build_full_analysis_prompt() -> str:
        """Build comprehensive full analysis prompt."""
        return """Analyze this image comprehensively. Provide detailed information about:

1. SCENE DESCRIPTION: Overall scene, setting, and context
2. OBJECTS: All significant objects, their positions and relationships
3. TEXT EXTRACTION: Any visible text in the image (OCR)
4. COLOR ANALYSIS: Dominant colors, color palette, mood
5. COMPOSITION: Visual composition, framing, perspective
6. TECHNICAL DETAILS: Image quality, lighting, focus
7. CONTEXT & INTERPRETATION: Implied meaning, purpose, audience

Provide structured, detailed responses for each category."""
    
    @staticmethod
    def build_objects_prompt() -> str:
        """Build object detection focused prompt."""
        return """Identify and describe all objects in this image. For each object provide:
- Object name/type
- Position in the image (e.g., center, top-left, background)
- Size/prominence relative to other elements
- Visual characteristics (color, shape, condition)
- Relationship to other objects

List all significant objects systematically."""
    
    @staticmethod
    def build_text_prompt() -> str:
        """Build OCR/text extraction focused prompt."""
        return """Extract and transcribe all visible text in this image. Include:
- Exact text content (word-for-word transcription)
- Text location and layout in the image
- Font style and characteristics (if discernible)
- Language (if identifiable)
- Text hierarchy and organization (headers, body text, captions, etc.)
- Any logos, signs, or branded text

Provide a complete and accurate transcription of all text elements."""
    
    @staticmethod
    def build_colors_prompt() -> str:
        """Build color analysis focused prompt."""
        return """Analyze the color composition of this image:
- Dominant colors (describe the main colors present)
- Color palette and harmony (complementary, analogous, monochromatic, etc.)
- Color temperature (warm/cool)
- Mood and emotional impact of the color scheme
- Color distribution across the image
- Any notable color contrasts or patterns

Provide detailed color analysis with specific color descriptions."""
    
    @staticmethod
    def build_scene_prompt() -> str:
        """Build scene understanding focused prompt."""
        return """Describe the scene in this image comprehensively:
- Setting and environment (indoor/outdoor, location type)
- Time of day and season (if apparent)
- Weather conditions (if visible)
- Atmosphere and mood
- Activity or events occurring
- Context and purpose of the scene
- People or subjects present (if any)
- Spatial relationships and depth

Provide a thorough description of what's happening in the scene."""
    
    @staticmethod
    def get_analysis_types() -> list:
        """
        Get list of available analysis types.
        
        Returns:
            List of analysis type strings
        """
        return ["full", "objects", "text", "colors", "scene"]
    
    @staticmethod
    def validate_analysis_type(analysis_type: str) -> bool:
        """
        Validate if analysis type is supported.
        
        Args:
            analysis_type: Type of analysis to validate
            
        Returns:
            True if valid, False otherwise
        """
        return analysis_type.lower() in PromptBuilder.get_analysis_types()
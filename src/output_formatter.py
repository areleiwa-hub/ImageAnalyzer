"""Output formatter for displaying analysis results."""

import json
from typing import Dict, Any, Optional
from pathlib import Path


class OutputFormatter:
    """Format analysis results for display or file output."""
    
    def __init__(self, text_width: int = 80):
        self.text_width = text_width
    
    def format_as_json(self, analysis_data: Dict[str, Any], pretty: bool = True) -> str:
        if pretty:
            return json.dumps(analysis_data, indent=2, ensure_ascii=False)
        return json.dumps(analysis_data, ensure_ascii=False)
    
    def format_as_text(self, analysis_data: Dict[str, Any]) -> str:
        lines = []
        lines.append("═" * self.text_width)
        lines.append(self._center_text("IMAGE ANALYSIS REPORT"))
        lines.append("═" * self.text_width)
        lines.append("")
        
        if "image_info" in analysis_data:
            lines.append("IMAGE INFORMATION")
            lines.append("─" * self.text_width)
            img_info = analysis_data["image_info"]
            lines.append(f"Filename:     {img_info.get('filename', 'N/A')}")
            lines.append(f"Format:       {img_info.get('format', 'N/A')}")
            dims = img_info.get('dimensions', {})
            lines.append(f"Dimensions:   {dims.get('width', 0)} x {dims.get('height', 0)} pixels")
            file_size_mb = img_info.get('file_size_mb', 0)
            lines.append(f"File Size:    {file_size_mb:.2f} MB")
            lines.append("")
        
        if analysis_data.get("status") == "success":
            analysis = analysis_data.get("analysis", {})
            analysis_type = analysis.get("type", "full").upper()
            lines.append(f"ANALYSIS ({analysis_type})")
            lines.append("─" * self.text_width)
            content = analysis.get("content", "No analysis content available")
            for line in content.split('\n'):
                lines.append(line if line.strip() else "")
            lines.append("")
        elif analysis_data.get("status") == "error":
            lines.append("ERROR")
            lines.append("─" * self.text_width)
            lines.append(f"❌ {analysis_data.get('error', 'Unknown error')}")
            lines.append("")
        
        if "metadata" in analysis_data:
            metadata = analysis_data["metadata"]
            lines.append("ANALYSIS METADATA")
            lines.append("─" * self.text_width)
            lines.append(f"Model:            {metadata.get('model', 'N/A')}")
            lines.append(f"Processing Time:  {metadata.get('processing_time', 0):.2f} seconds")
            lines.append(f"Analyzed At:      {metadata.get('analyzed_at', 'N/A')}")
            if "usage" in metadata and metadata["usage"]:
                usage = metadata["usage"]
                lines.append(f"Tokens Used:      {usage.get('total_tokens', 0)}")
            lines.append("")
        
        lines.append("═" * self.text_width)
        return "\n".join(lines)
    
    def _center_text(self, text: str) -> str:
        padding = (self.text_width - len(text)) // 2
        return " " * padding + text
    
    def write_to_file(self, content: str, filepath: str) -> None:
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def write_to_stdout(self, content: str) -> None:
        print(content)
    
    def output(self, analysis_data: Dict[str, Any], format_type: str = "text", 
               output_file: Optional[str] = None) -> None:
        if format_type == "json":
            content = self.format_as_json(analysis_data, pretty=True)
        else:
            content = self.format_as_text(analysis_data)
        
        if output_file:
            self.write_to_file(content, output_file)
        else:
            self.write_to_stdout(content)

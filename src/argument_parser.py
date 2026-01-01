"""Command-line argument parser for the Image Analyzer tool."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from src.prompt_builder import PromptBuilder


class ArgumentParser:
    """Parse and validate command-line arguments."""
    
    def __init__(self):
        """Initialize the argument parser."""
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """
        Create and configure the argument parser.
        
        Returns:
            Configured ArgumentParser instance
        """
        parser = argparse.ArgumentParser(
            prog='image-analyzer',
            description='Analyze images using Claude Vision API through IBM Services Essentials',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Basic analysis with default settings
  image-analyzer photo.jpg
  
  # JSON output saved to file
  image-analyzer photo.jpg --format json --output analysis.json
  
  # Focused analysis on objects only
  image-analyzer photo.jpg --analysis-type objects
  
  # Verbose mode with custom config
  image-analyzer photo.jpg --verbose --config ~/.my-config.yaml

For more information, visit: https://github.com/your-repo/image-analyzer
            """
        )
        
        # Positional arguments
        parser.add_argument(
            'image_path',
            type=str,
            help='Path to the image file to analyze'
        )
        
        # Optional arguments
        parser.add_argument(
            '-f', '--format',
            type=str,
            choices=['json', 'text'],
            default='text',
            help='Output format (default: text)'
        )
        
        parser.add_argument(
            '-o', '--output',
            type=str,
            default=None,
            help='Output file path (default: stdout)'
        )
        
        parser.add_argument(
            '-a', '--analysis-type',
            type=str,
            choices=PromptBuilder.get_analysis_types(),
            default='full',
            help='Type of analysis to perform (default: full)'
        )
        
        parser.add_argument(
            '-c', '--config',
            type=str,
            default=None,
            help='Path to configuration file (default: ~/.imageanalyzer/config.yaml)'
        )
        
        parser.add_argument(
            '-v', '--verbose',
            action='store_true',
            help='Enable verbose logging'
        )
        
        parser.add_argument(
            '--version',
            action='version',
            version='%(prog)s 1.0.0'
        )
        
        parser.add_argument(
            '--api-key',
            type=str,
            default=None,
            help='API key (overrides config file and environment variable)'
        )
        
        parser.add_argument(
            '--create-config',
            action='store_true',
            help='Create a default configuration file and exit'
        )
        
        return parser
    
    def parse_args(self, args: Optional[list] = None) -> argparse.Namespace:
        """
        Parse command-line arguments.
        
        Args:
            args: Optional list of arguments (defaults to sys.argv)
            
        Returns:
            Parsed arguments namespace
        """
        return self.parser.parse_args(args)
    
    def validate_args(self, args: argparse.Namespace) -> bool:
        """
        Validate parsed arguments.
        
        Args:
            args: Parsed arguments namespace
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If validation fails
        """
        # Skip validation for --create-config
        if hasattr(args, 'create_config') and args.create_config:
            return True
        
        # Validate image path exists
        image_path = Path(args.image_path)
        if not image_path.exists():
            raise ValueError(f"Image file not found: {args.image_path}")
        
        if not image_path.is_file():
            raise ValueError(f"Path is not a file: {args.image_path}")
        
        # Validate output directory exists (if output file specified)
        if args.output:
            output_path = Path(args.output)
            if output_path.parent != Path('.') and not output_path.parent.exists():
                raise ValueError(
                    f"Output directory does not exist: {output_path.parent}"
                )
        
        # Validate config file exists (if specified)
        if args.config:
            config_path = Path(args.config).expanduser()
            if not config_path.exists():
                raise ValueError(f"Config file not found: {args.config}")
        
        # Validate analysis type
        if not PromptBuilder.validate_analysis_type(args.analysis_type):
            valid_types = ", ".join(PromptBuilder.get_analysis_types())
            raise ValueError(
                f"Invalid analysis type: {args.analysis_type}. "
                f"Valid types: {valid_types}"
            )
        
        return True
    
    def print_help(self):
        """Print help message."""
        self.parser.print_help()


def parse_arguments(args: Optional[list] = None) -> argparse.Namespace:
    """
    Parse and validate command-line arguments.
    
    Args:
        args: Optional list of arguments (defaults to sys.argv)
        
    Returns:
        Validated arguments namespace
    """
    parser = ArgumentParser()
    parsed_args = parser.parse_args(args)
    
    try:
        parser.validate_args(parsed_args)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    
    return parsed_args
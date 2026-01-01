"""CLI interface for the Image Analyzer tool."""

import sys
import time
from pathlib import Path
from typing import Optional

from src.config_manager import ConfigManager
from src.logger import setup_logger
from src.error_handler import handle_error, ImageAnalyzerError
from src.argument_parser import parse_arguments
from src.image_processor import ImageProcessor
from src.api_client import APIClient
from src.prompt_builder import PromptBuilder
from src.response_processor import ResponseProcessor
from src.output_formatter import OutputFormatter


class ImageAnalyzerCLI:
    """Main CLI application class."""
    
    def __init__(self):
        """Initialize the CLI application."""
        self.config = None
        self.logger = None
        self.args = None
    
    def run(self, argv: Optional[list] = None) -> int:
        """
        Run the CLI application.
        
        Args:
            argv: Command-line arguments (defaults to sys.argv[1:])
            
        Returns:
            Exit code (0 for success, non-zero for errors)
        """
        try:
            # Parse arguments
            self.args = parse_arguments(argv)
            
            # Handle --create-config flag
            if hasattr(self.args, 'create_config') and self.args.create_config:
                return self._create_default_config()
            
            # Setup logger
            self.logger = setup_logger(
                verbose=self.args.verbose,
                log_file=None  # Could be configured
            )
            
            self.logger.info("Image Analyzer starting...")
            
            # Load configuration
            config_path = Path(self.args.config).expanduser() if self.args.config else None
            self.config = ConfigManager(config_path)
            
            # Override API key if provided via command line
            if hasattr(self.args, 'api_key') and self.args.api_key:
                self.config.config['api']['api_key'] = self.args.api_key
            
            # Validate configuration
            self.config.validate_config()
            
            # Perform analysis
            result = self._analyze_image()
            
            # Output results
            self._output_results(result)
            
            self.logger.info("Analysis completed successfully")
            return 0
            
        except ImageAnalyzerError as e:
            return handle_error(e, verbose=self.args.verbose if self.args else False)
        except Exception as e:
            return handle_error(e, verbose=self.args.verbose if self.args else False)
    
    def _analyze_image(self) -> dict:
        """
        Perform image analysis.
        
        Returns:
            Analysis results dictionary
        """
        start_time = time.time()
        
        # Initialize components
        image_processor = ImageProcessor(
            max_file_size_mb=self.config.get_max_file_size_mb(),
            max_dimensions=self.config.get_max_dimensions()
        )
        
        # Load and encode image
        self.logger.info(f"Loading image: {self.args.image_path}")
        image_base64, mime_type, metadata = image_processor.load_and_encode(
            self.args.image_path
        )
        
        file_size_mb = metadata['file_size'] / (1024 * 1024)
        self.logger.log_image_processing(self.args.image_path, file_size_mb)
        
        # Build prompt
        prompt = PromptBuilder.build_prompt(self.args.analysis_type)
        
        # Create API client
        api_client = APIClient(
            base_url=self.config.get_base_url(),
            api_key=self.config.get_api_key(),
            timeout=self.config.get_timeout(),
            max_retries=self.config.get_max_retries(),
            logger=self.logger
        )
        
        # Send API request
        self.logger.info("Sending analysis request to API...")
        api_response = api_client.analyze_image(
            image_base64=image_base64,
            prompt=prompt,
            media_type=mime_type
        )
        
        # Check for API errors
        if not api_response.success:
            from src.error_handler import APIError
            raise APIError(
                api_response.status_code,
                api_response.error or "Unknown API error"
            )
        
        # Process response
        processor = ResponseProcessor()
        processing_time = time.time() - start_time
        
        result = processor.process_response(
            api_response=api_response.data,
            image_metadata=metadata,
            analysis_type=self.args.analysis_type,
            processing_time=processing_time
        )
        
        self.logger.log_analysis_complete(processing_time)
        
        return result
    
    def _output_results(self, result: dict) -> None:
        """
        Output analysis results.
        
        Args:
            result: Analysis results dictionary
        """
        formatter = OutputFormatter(text_width=80)
        
        formatter.output(
            analysis_data=result,
            format_type=self.args.format,
            output_file=self.args.output
        )
        
        if self.args.output:
            self.logger.info(f"Results saved to: {self.args.output}")
    
    def _create_default_config(self) -> int:
        """
        Create default configuration file.
        
        Returns:
            Exit code
        """
        try:
            config = ConfigManager()
            config.save_default_config()
            print(f"✓ Default configuration created at: {config.DEFAULT_CONFIG_PATH}")
            print("\nPlease edit the configuration file to add your API key.")
            print("Alternatively, set the IMAGE_ANALYZER_API_KEY environment variable.")
            return 0
        except Exception as e:
            print(f"❌ Error creating configuration: {e}")
            return 1


def main(argv: Optional[list] = None) -> int:
    """
    Main entry point for the CLI application.
    
    Args:
        argv: Command-line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code
    """
    cli = ImageAnalyzerCLI()
    return cli.run(argv)


if __name__ == "__main__":
    sys.exit(main())
"""Configuration management for the Image Analyzer tool."""

from pathlib import Path
from typing import Optional, Dict, Any, List
import json
import os
import yaml

# Try to import dotenv for .env file support
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False


class ConfigManager:
    """Manage application configuration from multiple sources."""
    
    DEFAULT_CONFIG_PATH = Path.home() / ".imageanalyzer" / "config.yaml"
    
    DEFAULT_CONFIG = {
        "api": {
            "base_url": "https://servicesessentials.ibm.com/apis/v3",
            "api_key": "",
            "timeout": 60,
            "max_retries": 3
        },
        "image": {
            "max_file_size_mb": 10,
            "max_dimensions": 4096,
            "supported_formats": ["jpg", "jpeg", "png", "gif", "webp", "bmp", "tiff"]
        },
        "output": {
            "default_format": "text",
            "json_pretty_print": True,
            "text_width": 80
        },
        "logging": {
            "level": "INFO",
            "log_file": "~/.imageanalyzer/logs/analyzer.log"
        }
    }
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Optional path to configuration file
        """
        self.config_path = config_path or self.DEFAULT_CONFIG_PATH
        
        # Load .env file if available
        if DOTENV_AVAILABLE:
            # Look for .env in current directory and parent directories
            env_path = Path.cwd() / '.env'
            if env_path.exists():
                load_dotenv(env_path)
            else:
                # Try loading from default location
                load_dotenv()
        
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file and environment variables.
        Priority: Environment variables > Config file > Defaults
        
        Returns:
            Complete configuration dictionary
        """
        # Start with defaults
        config = self._deep_copy_dict(self.DEFAULT_CONFIG)
        
        # Override with config file if it exists
        if self.config_path.exists():
            try:
                file_config = self._load_config_file(self.config_path)
                config = self._merge_configs(config, file_config)
            except Exception as e:
                # If config file is invalid, use defaults and warn
                print(f"Warning: Could not load config file: {e}")
        
        # Override with environment variables
        # Try multiple environment variable names for flexibility
        api_key = (
            os.getenv('IMAGE_ANALYZER_API_KEY') or
            os.getenv('ANTHROPIC_API_KEY') or
            os.getenv('CLAUDE_API_KEY')
        )
        if api_key:
            config['api']['api_key'] = api_key
        
        base_url = (
            os.getenv('IMAGE_ANALYZER_BASE_URL') or
            os.getenv('ANTHROPIC_BASE_URL')
        )
        if base_url:
            config['api']['base_url'] = base_url
        
        return config
    
    def _load_config_file(self, path: Path) -> Dict[str, Any]:
        """
        Load configuration from YAML or JSON file.
        
        Args:
            path: Path to configuration file
            
        Returns:
            Configuration dictionary
        """
        with open(path, 'r') as f:
            if path.suffix in ['.yaml', '.yml']:
                return yaml.safe_load(f) or {}
            elif path.suffix == '.json':
                return json.load(f)
            else:
                raise ValueError(f"Unsupported config file format: {path.suffix}")
    
    def _deep_copy_dict(self, d: Dict) -> Dict:
        """Create a deep copy of a dictionary."""
        import copy
        return copy.deepcopy(d)
    
    def _merge_configs(self, base: Dict, override: Dict) -> Dict:
        """
        Recursively merge two configuration dictionaries.
        
        Args:
            base: Base configuration
            override: Configuration to override base with
            
        Returns:
            Merged configuration
        """
        result = self._deep_copy_dict(base)
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get_api_config(self) -> Dict[str, Any]:
        """Get API configuration."""
        return self.config.get('api', {})
    
    def get_image_config(self) -> Dict[str, Any]:
        """Get image processing configuration."""
        return self.config.get('image', {})
    
    def get_output_config(self) -> Dict[str, Any]:
        """Get output configuration."""
        return self.config.get('output', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.config.get('logging', {})
    
    def get_api_key(self) -> str:
        """Get API key from configuration."""
        return self.config.get('api', {}).get('api_key', '')
    
    def get_base_url(self) -> str:
        """Get API base URL from configuration."""
        return self.config.get('api', {}).get('base_url', '')
    
    def get_timeout(self) -> int:
        """Get API timeout from configuration."""
        return self.config.get('api', {}).get('timeout', 60)
    
    def get_max_retries(self) -> int:
        """Get max API retries from configuration."""
        return self.config.get('api', {}).get('max_retries', 3)
    
    def get_max_file_size_mb(self) -> int:
        """Get maximum file size in MB."""
        return self.config.get('image', {}).get('max_file_size_mb', 10)
    
    def get_max_dimensions(self) -> int:
        """Get maximum image dimensions."""
        return self.config.get('image', {}).get('max_dimensions', 4096)
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported image formats."""
        return self.config.get('image', {}).get('supported_formats', [])
    
    def validate_config(self) -> bool:
        """
        Validate that configuration is complete and valid.
        
        Returns:
            True if valid, raises ConfigError if invalid
        """
        from src.error_handler import ConfigError
        
        # Check required fields
        api_key = self.get_api_key()
        if not api_key:
            raise ConfigError(
                "API key is required. Set IMAGE_ANALYZER_API_KEY environment variable or add to config file."
            )
        
        base_url = self.get_base_url()
        if not base_url:
            raise ConfigError("API base URL is missing from configuration")
        
        return True
    
    def save_default_config(self, path: Optional[Path] = None) -> None:
        """
        Save default configuration to file.
        
        Args:
            path: Optional path to save config file (defaults to DEFAULT_CONFIG_PATH)
        """
        save_path = path or self.DEFAULT_CONFIG_PATH
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w') as f:
            yaml.dump(self.DEFAULT_CONFIG, f, default_flow_style=False, sort_keys=False)
        
        # Set restrictive permissions (user read/write only)
        save_path.chmod(0o600)
    
    def __repr__(self) -> str:
        """String representation of ConfigManager."""
        return f"ConfigManager(config_path={self.config_path})"
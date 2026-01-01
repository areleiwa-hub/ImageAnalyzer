#!/usr/bin/env python3
"""
Image Analyzer - Main Entry Point

A command-line tool for analyzing images using Claude Vision API through IBM Services Essentials.

Usage:
    python analyze_image.py <image_path> [options]
    
Examples:
    python analyze_image.py photo.jpg
    python analyze_image.py photo.jpg --format json --output analysis.json
    python analyze_image.py photo.jpg --analysis-type objects --verbose
"""

import sys
from src.cli import main

if __name__ == "__main__":
    sys.exit(main())
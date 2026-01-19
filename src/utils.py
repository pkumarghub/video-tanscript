"""
Utility functions for the video transcription application.
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Tuple


def check_ffmpeg_installed() -> Tuple[bool, str]:
    """
    Check if ffmpeg and ffprobe are installed and available in PATH.
    
    Returns:
        Tuple[bool, str]: (is_installed, error_message_with_instructions)
    """
    try:
        # Check ffmpeg
        subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        
        # Check ffprobe
        subprocess.run(
            ["ffprobe", "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        
        return True, ""
    
    except (subprocess.CalledProcessError, FileNotFoundError):
        error_msg = """
        FFmpeg is not installed or not found in PATH.
        
        Installation instructions:
        
        Windows:
        1. Download from https://ffmpeg.org/download.html
        2. Extract and add to PATH
        OR use: winget install ffmpeg
        
        macOS:
        brew install ffmpeg
        
        Linux (Ubuntu/Debian):
        sudo apt-get install ffmpeg
        
        Linux (Fedora):
        sudo dnf install ffmpeg
        """
        return False, error_msg


def create_temp_file(suffix: str) -> str:
    """
    Create a temporary file with the specified suffix.
    
    Args:
        suffix: File extension (e.g., '.wav')
    
    Returns:
        str: Path to the temporary file
    """
    temp_file = tempfile.NamedTemporaryFile(
        suffix=suffix,
        delete=False
    )
    temp_file.close()
    return temp_file.name


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable format.
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        str: Formatted duration (e.g., "1h 23m 45s")
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if secs > 0 or not parts:
        parts.append(f"{secs}s")
    
    return " ".join(parts)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file operations.
    
    Args:
        filename: Original filename
    
    Returns:
        str: Sanitized filename
    """
    # Remove path separators and special characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    
    # Limit length
    if len(filename) > 200:
        name, ext = os.path.splitext(filename)
        filename = name[:200-len(ext)] + ext
    
    return filename or "transcript"


def cleanup_temp_file(filepath: str) -> None:
    """
    Safely remove a temporary file.
    
    Args:
        filepath: Path to the file to remove
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass  # Silently ignore cleanup errors


def ensure_dir_exists(directory: str) -> None:
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        directory: Path to the directory
    """
    Path(directory).mkdir(parents=True, exist_ok=True)

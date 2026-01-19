"""
Video and audio processing module.

Handles video file validation, audio stream detection, and audio extraction.
"""

import os
import subprocess
from pathlib import Path
from typing import Tuple, Optional, Callable

from .config import SUPPORTED_FORMATS
from .utils import create_temp_file


class VideoProcessingError(Exception):
    """Base exception for video processing errors."""
    pass


class FFmpegNotFoundError(VideoProcessingError):
    """Raised when ffmpeg or ffprobe is not found."""
    pass


class VideoCorruptedError(VideoProcessingError):
    """Raised when video file is corrupted or unreadable."""
    pass


class UnsupportedFormatError(VideoProcessingError):
    """Raised when video format is not supported."""
    pass


def validate_video_file(video_path: str) -> Tuple[bool, str]:
    """
    Validate video file exists, is readable, and has supported format.
    
    Args:
        video_path: Path to the video file
    
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    # Check file exists
    if not os.path.exists(video_path):
        return False, "File does not exist."
    
    # Check file is readable
    if not os.path.isfile(video_path):
        return False, "Path is not a file."
    
    # Check file extension
    file_ext = Path(video_path).suffix.lower()
    if file_ext not in SUPPORTED_FORMATS:
        return False, f"Unsupported format. Supported formats: {', '.join(SUPPORTED_FORMATS)}"
    
    # Basic corruption check using ffprobe
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        
        if result.returncode != 0:
            return False, "Video file appears to be corrupted or unreadable."
        
        return True, ""
    
    except subprocess.TimeoutExpired:
        return False, "Video validation timed out. File may be corrupted."
    
    except FileNotFoundError:
        raise FFmpegNotFoundError("ffprobe not found. Please install ffmpeg.")


def has_audio_stream(video_path: str) -> bool:
    """
    Detect if video file contains an audio stream.
    
    Uses ffprobe to inspect video metadata without decoding.
    
    Args:
        video_path: Path to the video file
    
    Returns:
        bool: True if audio stream exists, False otherwise
    
    Raises:
        FFmpegNotFoundError: If ffprobe is not installed
        VideoCorruptedError: If video file is corrupted
    """
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "a:0",
                "-show_entries", "stream=codec_type",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        
        # If output contains "audio", audio stream exists
        output = result.stdout.decode('utf-8').strip()
        return output == "audio"
    
    except subprocess.TimeoutExpired:
        raise VideoCorruptedError("Audio detection timed out. File may be corrupted.")
    
    except FileNotFoundError:
        raise FFmpegNotFoundError("ffprobe not found. Please install ffmpeg.")


def extract_audio(
    video_path: str,
    output_path: Optional[str] = None,
    progress_callback: Optional[Callable[[float], None]] = None
) -> str:
    """
    Extract audio from video file to WAV format.
    
    Args:
        video_path: Path to the video file
        output_path: Optional output path for audio file. If None, creates temp file.
        progress_callback: Optional callback function for progress updates (0.0 to 1.0)
    
    Returns:
        str: Path to the extracted audio file
    
    Raises:
        FFmpegNotFoundError: If ffmpeg is not installed
        VideoProcessingError: If audio extraction fails
    """
    # Create output path if not provided
    if output_path is None:
        output_path = create_temp_file('.wav')
    
    try:
        # Extract audio using ffmpeg
        # -vn: no video
        # -acodec pcm_s16le: PCM 16-bit little-endian
        # -ar 16000: 16kHz sample rate (optimal for Whisper)
        # -ac 1: mono audio
        process = subprocess.Popen(
            [
                "ffmpeg",
                "-i", video_path,
                "-vn",
                "-acodec", "pcm_s16le",
                "-ar", "16000",
                "-ac", "1",
                "-y",  # Overwrite output file
                output_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for completion
        stdout, stderr = process.communicate()
        
        if process.returncode != 0:
            error_msg = stderr.decode('utf-8', errors='ignore')
            raise VideoProcessingError(f"Audio extraction failed: {error_msg}")
        
        # Verify output file was created
        if not os.path.exists(output_path):
            raise VideoProcessingError("Audio extraction failed: output file not created.")
        
        if progress_callback:
            progress_callback(1.0)
        
        return output_path
    
    except FileNotFoundError:
        raise FFmpegNotFoundError("ffmpeg not found. Please install ffmpeg.")
    
    except Exception as e:
        # Clean up output file if it exists
        if output_path and os.path.exists(output_path):
            try:
                os.remove(output_path)
            except Exception:
                pass
        raise VideoProcessingError(f"Audio extraction failed: {str(e)}")


def get_video_duration(video_path: str) -> float:
    """
    Get video duration in seconds.
    
    Args:
        video_path: Path to the video file
    
    Returns:
        float: Duration in seconds
    
    Raises:
        FFmpegNotFoundError: If ffprobe is not installed
        VideoProcessingError: If duration cannot be determined
    """
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                video_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10
        )
        
        if result.returncode != 0:
            raise VideoProcessingError("Could not determine video duration.")
        
        duration_str = result.stdout.decode('utf-8').strip()
        return float(duration_str)
    
    except (ValueError, subprocess.TimeoutExpired):
        raise VideoProcessingError("Could not determine video duration.")
    
    except FileNotFoundError:
        raise FFmpegNotFoundError("ffprobe not found. Please install ffmpeg.")

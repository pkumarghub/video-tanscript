"""
Audio transcription module using OpenAI Whisper.

Handles loading Whisper models and transcribing audio files.
"""

import os
from typing import Optional, Callable

import whisper

from .config import WHISPER_MODEL_SIZE


class TranscriptionError(Exception):
    """Base exception for transcription errors."""
    pass


class ModelLoadError(TranscriptionError):
    """Raised when Whisper model fails to load."""
    pass


# Global model cache
_model_cache = {}


def get_whisper_model(model_size: str = WHISPER_MODEL_SIZE):
    """
    Load and cache Whisper model.
    
    Args:
        model_size: Model size (tiny, base, small, medium, large)
    
    Returns:
        Whisper model instance
    
    Raises:
        ModelLoadError: If model fails to load
    """
    global _model_cache
    
    if model_size in _model_cache:
        return _model_cache[model_size]
    
    try:
        model = whisper.load_model(model_size)
        _model_cache[model_size] = model
        return model
    
    except Exception as e:
        raise ModelLoadError(f"Failed to load Whisper model '{model_size}': {str(e)}")


def transcribe_audio(
    audio_path: str,
    model_size: str = WHISPER_MODEL_SIZE,
    language: Optional[str] = None,
    progress_callback: Optional[Callable[[str], None]] = None
) -> str:
    """
    Transcribe audio file using OpenAI Whisper.
    
    Args:
        audio_path: Path to the audio file
        model_size: Whisper model size (tiny, base, small, medium, large)
        language: Optional language code (e.g., 'en', 'es'). Auto-detected if None.
        progress_callback: Optional callback for progress updates
    
    Returns:
        str: Transcribed text
    
    Raises:
        TranscriptionError: If transcription fails
        ModelLoadError: If model fails to load
    """
    # Validate audio file exists
    if not os.path.exists(audio_path):
        raise TranscriptionError(f"Audio file not found: {audio_path}")
    
    try:
        # Update progress
        if progress_callback:
            progress_callback("Loading Whisper model...")
        
        # Load model
        model = get_whisper_model(model_size)
        
        # Update progress
        if progress_callback:
            progress_callback("Transcribing audio...")
        
        # Transcribe
        transcribe_options = {
            "fp16": False,  # Use FP32 for better compatibility
            "verbose": False
        }
        
        if language:
            transcribe_options["language"] = language
        
        result = model.transcribe(audio_path, **transcribe_options)
        
        # Extract text
        transcript = result.get("text", "").strip()
        
        if not transcript:
            raise TranscriptionError("Transcription produced empty result.")
        
        # Update progress
        if progress_callback:
            progress_callback("Transcription complete!")
        
        return transcript
    
    except ModelLoadError:
        raise
    
    except Exception as e:
        raise TranscriptionError(f"Transcription failed: {str(e)}")


def get_available_models() -> list:
    """
    Get list of available Whisper model sizes.
    
    Returns:
        list: Available model sizes
    """
    return ["tiny", "base", "small", "medium", "large"]


def estimate_transcription_time(duration_seconds: float, model_size: str = "base") -> float:
    """
    Estimate transcription time based on audio duration and model size.
    
    This is a rough estimate. Actual time depends on hardware.
    
    Args:
        duration_seconds: Audio duration in seconds
        model_size: Whisper model size
    
    Returns:
        float: Estimated transcription time in seconds
    """
    # Rough estimates (CPU-based, will be faster on GPU)
    speed_factors = {
        "tiny": 0.1,    # ~10% of audio duration
        "base": 0.2,    # ~20% of audio duration
        "small": 0.4,   # ~40% of audio duration
        "medium": 0.8,  # ~80% of audio duration
        "large": 1.5    # ~150% of audio duration
    }
    
    factor = speed_factors.get(model_size, 0.2)
    return duration_seconds * factor

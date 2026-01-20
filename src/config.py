"""
Configuration constants for the video transcription application.
"""

# Supported video formats
SUPPORTED_FORMATS = [".mp4", ".mkv", ".mov", ".avi"]

# Maximum video duration (seconds)
MAX_VIDEO_DURATION = 3600  # 1 hour

# Whisper model configuration
WHISPER_MODEL_SIZE = "base"  # Options: tiny, base, small, medium, large

# LLM configuration (optional, fully local via Ollama)
ENABLE_LLM_ENHANCEMENT = True
LLM_PROVIDER = "ollama"  # Local LLM via Ollama
LLM_MODEL = "llama3.2"  # Options: llama3.2, mistral, phi3

# Temporary file settings
TEMP_DIR = "./temp"
CLEANUP_TEMP_FILES = True

# UI settings
APP_TITLE = "Video Transcription Tool"
MAX_UPLOAD_SIZE_MB = 500

# Audio extraction settings
AUDIO_SAMPLE_RATE = 16000  # 16kHz for Whisper
AUDIO_CHANNELS = 1  # Mono

# OCR settings
ENABLE_OCR = True
OCR_FRAME_RATE = 1  # Extract 1 frame per second
OCR_MAX_FRAMES = 300  # Maximum frames to process (5 minutes at 1 FPS)
OCR_LANGUAGES = ['en']  # Default to English, can add more
OCR_SIMILARITY_THRESHOLD = 0.85  # Text similarity threshold for duplicate filtering
OCR_MIN_CONFIDENCE = 0.5  # Minimum OCR confidence score

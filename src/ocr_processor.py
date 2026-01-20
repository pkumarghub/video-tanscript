"""
OCR processing module for extracting text from video frames.

Handles frame extraction, text detection, and transcript generation
for videos without audio.
"""

import os
import cv2
import easyocr
import numpy as np
from pathlib import Path
from typing import List, Tuple, Optional, Callable, Dict
from difflib import SequenceMatcher

from .config import (
    OCR_FRAME_RATE,
    OCR_MAX_FRAMES,
    OCR_LANGUAGES,
    OCR_SIMILARITY_THRESHOLD,
    OCR_MIN_CONFIDENCE
)
from .utils import create_temp_file
from .video_processor import get_video_duration, VideoProcessingError


class OCRError(Exception):
    """Base exception for OCR processing errors."""
    pass


class TextEntry:
    """Represents a text entry detected in a video frame."""
    
    def __init__(self, text: str, timestamp: float, confidence: float):
        """
        Initialize a text entry.
        
        Args:
            text: Detected text content
            timestamp: Time in seconds when text appeared
            confidence: OCR confidence score (0.0 to 1.0)
        """
        self.text = text.strip()
        self.timestamp = timestamp
        self.confidence = confidence
    
    def __repr__(self):
        return f"TextEntry(text='{self.text[:30]}...', timestamp={self.timestamp:.2f}s, confidence={self.confidence:.2f})"


def extract_frames(
    video_path: str,
    fps: float = OCR_FRAME_RATE,
    max_frames: int = OCR_MAX_FRAMES,
    progress_callback: Optional[Callable[[float], None]] = None
) -> List[Tuple[np.ndarray, float]]:
    """
    Extract frames from video at specified intervals.
    
    Args:
        video_path: Path to the video file
        fps: Frames per second to extract (default: 1 FPS)
        max_frames: Maximum number of frames to extract
        progress_callback: Optional callback for progress updates (0.0 to 1.0)
    
    Returns:
        List of tuples (frame_array, timestamp_in_seconds)
    
    Raises:
        OCRError: If frame extraction fails
    """
    try:
        # Open video file
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise OCRError("Could not open video file for frame extraction")
        
        # Get video properties
        video_fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = get_video_duration(video_path)
        
        # Calculate frame interval
        frame_interval = int(video_fps / fps)
        
        frames = []
        frame_count = 0
        extracted_count = 0
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Extract frame at intervals
            if frame_count % frame_interval == 0:
                timestamp = frame_count / video_fps
                frames.append((frame, timestamp))
                extracted_count += 1
                
                # Update progress
                if progress_callback:
                    progress = min(extracted_count / max_frames, 1.0)
                    progress_callback(progress * 0.3)  # 30% of total progress
                
                # Stop if max frames reached
                if extracted_count >= max_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        
        if not frames:
            raise OCRError("No frames could be extracted from video")
        
        return frames
    
    except cv2.error as e:
        raise OCRError(f"OpenCV error during frame extraction: {str(e)}")
    
    except Exception as e:
        raise OCRError(f"Frame extraction failed: {str(e)}")


def detect_text_in_frame(
    frame: np.ndarray,
    reader: easyocr.Reader,
    min_confidence: float = OCR_MIN_CONFIDENCE
) -> List[Tuple[str, float]]:
    """
    Detect text in a single video frame using OCR.
    
    Args:
        frame: Video frame as numpy array (BGR format from OpenCV)
        reader: EasyOCR Reader instance
        min_confidence: Minimum confidence threshold for text detection
    
    Returns:
        List of tuples (detected_text, confidence_score)
    """
    try:
        # EasyOCR expects RGB format
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Run OCR
        results = reader.readtext(frame_rgb)
        
        # Filter by confidence and extract text
        detected_texts = []
        for (bbox, text, confidence) in results:
            if confidence >= min_confidence:
                detected_texts.append((text.strip(), confidence))
        
        return detected_texts
    
    except Exception as e:
        # Return empty list on error, don't fail entire process
        return []


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two text strings.
    
    Args:
        text1: First text string
        text2: Second text string
    
    Returns:
        Similarity score between 0.0 and 1.0
    """
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def filter_duplicate_text(
    text_entries: List[TextEntry],
    similarity_threshold: float = OCR_SIMILARITY_THRESHOLD
) -> List[TextEntry]:
    """
    Filter out duplicate or very similar text entries.
    
    Args:
        text_entries: List of TextEntry objects
        similarity_threshold: Similarity threshold (0.0 to 1.0) for considering text as duplicate
    
    Returns:
        Filtered list of unique TextEntry objects
    """
    if not text_entries:
        return []
    
    filtered = [text_entries[0]]  # Always keep first entry
    
    for entry in text_entries[1:]:
        # Check similarity with all previously kept entries
        is_duplicate = False
        
        for kept_entry in filtered:
            similarity = calculate_text_similarity(entry.text, kept_entry.text)
            
            if similarity >= similarity_threshold:
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered.append(entry)
    
    return filtered


def format_ocr_transcript(text_entries: List[TextEntry]) -> str:
    """
    Format OCR text entries into a readable transcript.
    
    Args:
        text_entries: List of TextEntry objects
    
    Returns:
        Formatted transcript string
    """
    if not text_entries:
        return "No text detected in video."
    
    transcript_lines = []
    transcript_lines.append("=== OCR Transcript ===\n")
    transcript_lines.append("Text extracted from video frames:\n")
    
    for entry in text_entries:
        # Format timestamp as MM:SS
        minutes = int(entry.timestamp // 60)
        seconds = int(entry.timestamp % 60)
        timestamp_str = f"[{minutes:02d}:{seconds:02d}]"
        
        # Add entry with timestamp
        transcript_lines.append(f"{timestamp_str} {entry.text}")
    
    transcript_lines.append(f"\n--- Total text entries: {len(text_entries)} ---")
    
    return "\n".join(transcript_lines)


def generate_ocr_transcript(
    video_path: str,
    fps: float = OCR_FRAME_RATE,
    languages: List[str] = None,
    progress_callback: Optional[Callable[[float], None]] = None
) -> str:
    """
    Generate transcript from video using OCR on frames.
    
    Main pipeline that orchestrates frame extraction, OCR, and transcript generation.
    
    Args:
        video_path: Path to the video file
        fps: Frames per second to extract
        languages: List of language codes for OCR (default: ['en'])
        progress_callback: Optional callback for progress updates (0.0 to 1.0)
    
    Returns:
        Formatted transcript string
    
    Raises:
        OCRError: If OCR processing fails
    """
    if languages is None:
        languages = OCR_LANGUAGES
    
    try:
        # Initialize EasyOCR reader
        if progress_callback:
            progress_callback(0.0)
        
        reader = easyocr.Reader(languages, gpu=True)
        
        if progress_callback:
            progress_callback(0.1)
        
        # Step 1: Extract frames
        frames = extract_frames(
            video_path,
            fps=fps,
            max_frames=OCR_MAX_FRAMES,
            progress_callback=lambda p: progress_callback(0.1 + p * 0.2) if progress_callback else None
        )
        
        if progress_callback:
            progress_callback(0.3)
        
        # Step 2: Run OCR on each frame
        text_entries = []
        total_frames = len(frames)
        
        for idx, (frame, timestamp) in enumerate(frames):
            detected_texts = detect_text_in_frame(frame, reader)
            
            # Create TextEntry for each detected text
            for text, confidence in detected_texts:
                if text:  # Only add non-empty text
                    text_entries.append(TextEntry(text, timestamp, confidence))
            
            # Update progress (30% to 80%)
            if progress_callback:
                progress = 0.3 + (idx + 1) / total_frames * 0.5
                progress_callback(progress)
        
        if progress_callback:
            progress_callback(0.8)
        
        # Step 3: Filter duplicates
        filtered_entries = filter_duplicate_text(text_entries)
        
        if progress_callback:
            progress_callback(0.9)
        
        # Step 4: Format transcript
        transcript = format_ocr_transcript(filtered_entries)
        
        if progress_callback:
            progress_callback(1.0)
        
        return transcript
    
    except OCRError:
        raise
    
    except Exception as e:
        raise OCRError(f"OCR transcript generation failed: {str(e)}")


def is_ocr_available() -> bool:
    """
    Check if OCR dependencies are available.
    
    Returns:
        True if EasyOCR is available, False otherwise
    """
    try:
        import easyocr
        import cv2
        return True
    except ImportError:
        return False

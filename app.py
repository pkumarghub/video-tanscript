"""
Video Transcription Application

Main entry point for the Streamlit application.
"""

import streamlit as st

from src.utils import check_ffmpeg_installed
from src.ui import render_app


def main():
    """
    Main application entry point.
    """
    # Check for ffmpeg/ffprobe
    is_installed, error_msg = check_ffmpeg_installed()
    
    if not is_installed:
        st.set_page_config(
            page_title="Video Transcription Tool",
            page_icon="🎥"
        )
        
        st.error("❌ FFmpeg Not Found")
        st.markdown(error_msg)
        st.stop()
    
    # Render main UI
    render_app()


if __name__ == "__main__":
    main()

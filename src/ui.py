"""
Streamlit UI for the video transcription application.
"""

import os
from pathlib import Path

import streamlit as st

from .config import (
    APP_TITLE,
    SUPPORTED_FORMATS,
    MAX_VIDEO_DURATION,
    WHISPER_MODEL_SIZE,
    ENABLE_LLM_ENHANCEMENT
)
from .video_processor import (
    validate_video_file,
    has_audio_stream,
    extract_audio,
    get_video_duration,
    VideoProcessingError,
    FFmpegNotFoundError
)
from .transcriber import transcribe_audio, TranscriptionError, estimate_transcription_time
from .llm_pipeline import enhance_transcript, is_ollama_available
from .utils import format_duration, sanitize_filename, cleanup_temp_file


def render_app():
    """
    Render the main Streamlit application UI.
    """
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🎥",
        layout="centered"
    )
    
    st.title("🎥 " + APP_TITLE)
    st.markdown("Upload a video file to generate a transcript using AI.")
    
    # File upload section
    st.subheader("📁 Upload Video")
    
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=[fmt.lstrip('.') for fmt in SUPPORTED_FORMATS],
        help=f"Supported formats: {', '.join(SUPPORTED_FORMATS)}"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        temp_video_path = f"temp_{uploaded_file.name}"
        
        with open(temp_video_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Display file info
        file_size_mb = os.path.getsize(temp_video_path) / (1024 * 1024)
        st.info(f"📄 **File:** {uploaded_file.name} ({file_size_mb:.2f} MB)")
        
        # Validate video file
        is_valid, error_msg = validate_video_file(temp_video_path)
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
            cleanup_temp_file(temp_video_path)
            return
        
        # Check video duration
        try:
            duration = get_video_duration(temp_video_path)
            st.info(f"⏱️ **Duration:** {format_duration(duration)}")
            
            if duration > MAX_VIDEO_DURATION:
                st.warning(f"⚠️ Video is longer than {format_duration(MAX_VIDEO_DURATION)}. Processing may take a while.")
        
        except Exception as e:
            st.warning(f"⚠️ Could not determine video duration: {str(e)}")
        
        # Check for audio stream
        try:
            has_audio = has_audio_stream(temp_video_path)
            
            if not has_audio:
                st.warning("⚠️ **This video does not contain an audio track.**")
                st.info("💡 You can still generate a transcript by extracting text from video frames using OCR.")
                
                # Import OCR module
                try:
                    from .ocr_processor import generate_ocr_transcript, is_ocr_available
                    from .config import ENABLE_OCR, OCR_FRAME_RATE
                    
                    if not ENABLE_OCR or not is_ocr_available():
                        st.error("❌ OCR is not available. Please install required dependencies.")
                        cleanup_temp_file(temp_video_path)
                        return
                    
                    # OCR Settings
                    st.subheader("⚙️ OCR Settings")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        ocr_fps = st.slider(
                            "Frame Rate (FPS)",
                            min_value=0.5,
                            max_value=2.0,
                            value=float(OCR_FRAME_RATE),
                            step=0.5,
                            help="How many frames per second to analyze. Higher = more accurate but slower"
                        )
                    
                    with col2:
                        ocr_language = st.selectbox(
                            "OCR Language",
                            ["English", "Spanish", "French", "German", "Chinese"],
                            help="Language of text in the video"
                        )
                    
                    # Map language selection
                    language_map = {
                        "English": "en",
                        "Spanish": "es",
                        "French": "fr",
                        "German": "de",
                        "Chinese": "ch_sim"
                    }
                    ocr_lang_code = language_map.get(ocr_language, "en")
                    
                    st.info("ℹ️ **Note:** OCR extracts text visible on screen (e.g., subtitles, presentations). First run may take longer as models are downloaded.")
                    
                    # Generate OCR transcript button
                    if st.button("🔍 Generate Transcript from Video Text", type="primary"):
                        try:
                            # Progress tracking
                            progress_bar = st.progress(0)
                            status_text = st.empty()
                            
                            status_text.text("🔍 Initializing OCR engine...")
                            
                            # Generate OCR transcript
                            transcript = generate_ocr_transcript(
                                temp_video_path,
                                fps=ocr_fps,
                                languages=[ocr_lang_code],
                                progress_callback=lambda p: progress_bar.progress(p)
                            )
                            
                            # Complete
                            status_text.text("✅ OCR processing complete!")
                            
                            # Display transcript
                            st.subheader("📄 OCR Transcript")
                            st.text_area(
                                "Extracted Text",
                                transcript,
                                height=300,
                                label_visibility="collapsed"
                            )
                            
                            # Download button
                            filename = sanitize_filename(Path(uploaded_file.name).stem)
                            st.download_button(
                                label="📥 Download OCR Transcript",
                                data=transcript,
                                file_name=f"{filename}_ocr_transcript.txt",
                                mime="text/plain"
                            )
                            
                            # Cleanup
                            cleanup_temp_file(temp_video_path)
                        
                        except Exception as e:
                            st.error(f"❌ OCR processing failed: {str(e)}")
                            st.info("Try adjusting the frame rate or ensure the video contains visible text.")
                            cleanup_temp_file(temp_video_path)
                    
                    else:
                        # Show download option for status message if user doesn't want OCR
                        st.markdown("---")
                        st.markdown("**Or download a status message:**")
                        status_message = f"Video: {uploaded_file.name}\n\nThis video does not contain an audio track.\nNo audio transcript can be generated."
                        
                        st.download_button(
                            label="📥 Download Status Message",
                            data=status_message,
                            file_name=f"{Path(uploaded_file.name).stem}_no_audio.txt",
                            mime="text/plain"
                        )
                
                except ImportError as e:
                    st.error(f"❌ OCR dependencies not installed: {str(e)}")
                    st.info("Install OCR dependencies with: `pip install easyocr opencv-python Pillow`")
                    cleanup_temp_file(temp_video_path)
                
                return
            
            st.success("✅ Audio stream detected!")

        
        except FFmpegNotFoundError as e:
            st.error(f"❌ {str(e)}")
            cleanup_temp_file(temp_video_path)
            return
        
        except Exception as e:
            st.error(f"❌ Error checking audio: {str(e)}")
            cleanup_temp_file(temp_video_path)
            return
        
        # Transcription settings
        st.subheader("⚙️ Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            model_size = st.selectbox(
                "Whisper Model",
                ["tiny", "base", "small", "medium", "large"],
                index=1,  # Default to "base"
                help="Larger models are more accurate but slower"
            )
        
        with col2:
            language = st.selectbox(
                "Language",
                ["Auto-detect", "English", "Spanish", "French", "German", "Chinese"],
                help="Leave as Auto-detect for automatic language detection"
            )
        
        # Map language selection
        language_code = None if language == "Auto-detect" else {
            "English": "en",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Chinese": "zh"
        }.get(language)
        
        # LLM enhancement option (if enabled)
        use_enhancement = False
        if ENABLE_LLM_ENHANCEMENT and is_ollama_available():
            use_enhancement = st.checkbox(
                "🤖 Enhance transcript with AI",
                help="Use local LLM to improve formatting and readability"
            )
        
        # Generate transcript button
        if st.button("🎬 Generate Transcript", type="primary"):
            try:
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Step 1: Extract audio
                status_text.text("🔊 Extracting audio...")
                progress_bar.progress(0.2)
                
                audio_path = extract_audio(temp_video_path)
                
                # Step 2: Transcribe
                status_text.text("📝 Transcribing audio (this may take a while)...")
                progress_bar.progress(0.4)
                
                # Estimate time
                try:
                    est_time = estimate_transcription_time(duration, model_size)
                    status_text.text(f"📝 Transcribing audio (estimated time: {format_duration(est_time)})...")
                except Exception:
                    pass
                
                transcript = transcribe_audio(
                    audio_path,
                    model_size=model_size,
                    language=language_code
                )
                
                progress_bar.progress(0.8)
                
                # Step 3: Optional enhancement
                if use_enhancement:
                    status_text.text("🤖 Enhancing transcript...")
                    transcript = enhance_transcript(transcript, enhancement_type="format")
                
                # Complete
                progress_bar.progress(1.0)
                status_text.text("✅ Transcription complete!")
                
                # Display transcript
                st.subheader("📄 Transcript")
                st.text_area(
                    "Generated Transcript",
                    transcript,
                    height=300,
                    label_visibility="collapsed"
                )
                
                # Download button
                filename = sanitize_filename(Path(uploaded_file.name).stem)
                st.download_button(
                    label="📥 Download Transcript",
                    data=transcript,
                    file_name=f"{filename}_transcript.txt",
                    mime="text/plain"
                )
                
                # Cleanup
                cleanup_temp_file(audio_path)
                cleanup_temp_file(temp_video_path)
            
            except FFmpegNotFoundError as e:
                st.error(f"❌ {str(e)}")
                cleanup_temp_file(temp_video_path)
            
            except TranscriptionError as e:
                st.error(f"❌ Transcription failed: {str(e)}")
                st.info("Try using a smaller model or a shorter video.")
                cleanup_temp_file(temp_video_path)
            
            except VideoProcessingError as e:
                st.error(f"❌ Video processing failed: {str(e)}")
                cleanup_temp_file(temp_video_path)
            
            except Exception as e:
                st.error(f"❌ An unexpected error occurred: {str(e)}")
                cleanup_temp_file(temp_video_path)
    
    else:
        st.info("👆 Upload a video file to get started")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "**Note:** All processing is done locally on your machine. "
        "No data is sent to external servers."
    )

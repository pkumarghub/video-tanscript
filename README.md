# Video Transcription Tool

A production-grade Python application that transcribes video files using AI. Intelligently detects audio presence and gracefully handles videos without audio.

## ✨ Features

- 🎥 Supports multiple video formats (`.mp4`, `.mkv`, `.mov`, `.avi`)
- 🔍 Intelligent audio stream detection
- 🎯 Accurate transcription using OpenAI Whisper (local, no API)
- 🤖 Optional AI enhancement using local LLMs (Ollama)
- 📝 **OCR support for videos without audio** - Extract text from video frames
- 🚫 Graceful handling of videos without audio or text
- 📥 Download transcripts as text files
- 🔒 100% local processing - no data sent to external servers
- 🆓 Completely free and open-source

## 🔧 System Requirements

- **Python**: 3.10 or higher
- **FFmpeg**: Required for video/audio processing
- **Ollama**: Optional, for AI transcript enhancement

## 📦 Installation

### 1. Install FFmpeg

**Windows:**
```bash
winget install ffmpeg
```
Or download from [ffmpeg.org](https://ffmpeg.org/download.html)

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install ffmpeg
```

**Linux (Fedora):**
```bash
sudo dnf install ffmpeg
```

### 2. Install Python Dependencies

```bash
# Clone or download this repository
cd video-transcript

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Optional: Install Ollama (for AI enhancement)

Download and install from [ollama.ai](https://ollama.ai)

Then pull a model:
```bash
ollama pull llama3.2
```

## 🚀 Usage

### Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

### Using the Application

1. **Upload a video file** (`.mp4`, `.mkv`, `.mov`, or `.avi`)
2. **Select Whisper model size** (base recommended for balance of speed/accuracy)
3. **Choose language** (or leave as Auto-detect)
4. **Click "Generate Transcript"**
5. **Download the transcript** as a text file

### Videos Without Audio

If you upload a video without an audio track:
- The app will detect this and offer OCR (Optical Character Recognition) as an alternative
- You can extract text visible on screen (e.g., subtitles, presentations, captions)
- Configure frame rate and language for OCR processing
- Download the extracted text as a transcript

**OCR works best with:**
- Videos with clear, high-contrast text
- Presentations or slideshows
- Videos with burned-in subtitles
- Educational content with on-screen text

**Note:** First OCR run will download EasyOCR models (~100MB). Processing time depends on video length and frame rate.

## ⚙️ Configuration

Edit `src/config.py` to customize:

**Whisper Settings:**
- `WHISPER_MODEL_SIZE`: Default Whisper model (`tiny`, `base`, `small`, `medium`, `large`)

**LLM Enhancement:**
- `ENABLE_LLM_ENHANCEMENT`: Enable/disable AI enhancement
- `LLM_MODEL`: Ollama model to use for enhancement

**OCR Settings:**
- `ENABLE_OCR`: Enable/disable OCR for videos without audio
- `OCR_FRAME_RATE`: Frames per second to extract (default: 1 FPS)
- `OCR_MAX_FRAMES`: Maximum frames to process (default: 300)
- `OCR_LANGUAGES`: Default OCR languages (default: `['en']`)
- `OCR_SIMILARITY_THRESHOLD`: Duplicate text filtering threshold (default: 0.85)
- `OCR_MIN_CONFIDENCE`: Minimum OCR confidence score (default: 0.5)

**General:**
- `MAX_VIDEO_DURATION`: Maximum video length in seconds
- `SUPPORTED_FORMATS`: List of supported video formats

## 🏗️ Architecture

```
video-transcript/
├── app.py                  # Application entry point
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration constants
│   ├── ui.py              # Streamlit UI
│   ├── video_processor.py # Video/audio handling
│   ├── transcriber.py     # Whisper transcription
│   ├── ocr_processor.py   # OCR text extraction (NEW)
│   ├── llm_pipeline.py    # LangChain/Ollama enhancement
│   └── utils.py           # Helper functions
├── requirements.txt
└── README.md
```

## 🔍 How It Works

### Audio Detection

The application uses `ffprobe` (part of FFmpeg) to inspect video metadata:

```bash
ffprobe -v error -select_streams a:0 -show_entries stream=codec_type -of default=noprint_wrappers=1:nokey=1 <video_file>
```

- If output is "audio" → Audio stream exists
- If output is empty → No audio stream

This method is:
- ✅ Fast (no decoding required)
- ✅ Accurate (reads actual stream metadata)
- ✅ Reliable across all video formats

### Transcription

Uses OpenAI Whisper (open-source, MIT license):
- Runs completely locally on your machine
- No API calls or costs
- Multiple model sizes available (tiny to large)
- Supports automatic language detection

### LLM Enhancement (Optional)

Uses LangChain with Ollama for local LLM processing:
- **Why LangChain?** Simple linear processing flow (transcribe → enhance → output)
- **Why not LangGraph?** No need for complex state management or retry logic
- **100% local**: No external API calls, complete privacy

### OCR Processing (For Videos Without Audio)

Uses EasyOCR and OpenCV for text extraction from video frames:
- **Frame Extraction**: Extracts frames at configurable intervals (default: 1 FPS)
- **Text Detection**: Uses EasyOCR to detect and extract text from each frame
- **Duplicate Filtering**: Removes similar/duplicate text across consecutive frames
- **Transcript Generation**: Combines detected text chronologically with timestamps
- **Multi-language Support**: Supports 80+ languages including English, Spanish, French, German, Chinese
- **100% local**: All processing happens on your machine, no external API calls

**How it works:**
1. Video frames are extracted at specified FPS using OpenCV
2. Each frame is analyzed using EasyOCR to detect text regions
3. Text similarity algorithm filters out duplicates across frames
4. Detected text is formatted with timestamps into a readable transcript

## 🐛 Troubleshooting

### "FFmpeg Not Found" Error

Make sure FFmpeg is installed and in your system PATH:
```bash
ffmpeg -version
ffprobe -version
```

### Transcription is Slow

- Try a smaller Whisper model (`tiny` or `base`)
- Ensure you have a GPU for faster processing (Whisper will use it automatically)
- Consider shorter video clips for testing

### Out of Memory Error

- Use a smaller Whisper model
- Close other applications
- Process shorter video segments

### OCR Not Detecting Text

- Ensure video has clear, visible text on screen
- Try adjusting the frame rate (higher FPS = more frames analyzed)
- Check that the correct language is selected
- Verify text has good contrast with background

### OCR Models Download Slow

- First run downloads EasyOCR models (~100MB)
- Subsequent runs will use cached models
- Check your internet connection for initial download

## 📝 License

This project uses the following open-source components:

- **Streamlit**: Apache 2.0
- **OpenAI Whisper**: MIT
- **LangChain**: MIT
- **FFmpeg**: LGPL/GPL
- **Ollama**: MIT
- **EasyOCR**: Apache 2.0
- **OpenCV**: Apache 2.0

## 🤝 Contributing

This is a production-ready, lean application. Contributions should maintain:
- Clean architecture
- PEP8 compliance
- Comprehensive docstrings
- No external API dependencies

## 📧 Support

For issues or questions, please check:
1. FFmpeg is properly installed
2. Python version is 3.10+
3. All dependencies are installed
4. Video file is not corrupted

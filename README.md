# Video Transcription Tool

A production-grade Python application that transcribes video files using AI. Intelligently detects audio presence and gracefully handles videos without audio.

## ✨ Features

- 🎥 Supports multiple video formats (`.mp4`, `.mkv`, `.mov`, `.avi`)
- 🔍 Intelligent audio stream detection
- 🎯 Accurate transcription using OpenAI Whisper (local, no API)
- 🤖 Optional AI enhancement using local LLMs (Ollama)
- 🚫 Graceful handling of videos without audio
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
- The app will detect this and show a clear message
- No transcription will be attempted
- You can download a status message as a text file

## ⚙️ Configuration

Edit `src/config.py` to customize:

- `WHISPER_MODEL_SIZE`: Default Whisper model (`tiny`, `base`, `small`, `medium`, `large`)
- `ENABLE_LLM_ENHANCEMENT`: Enable/disable AI enhancement
- `LLM_MODEL`: Ollama model to use for enhancement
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

## 📝 License

This project uses the following open-source components:

- **Streamlit**: Apache 2.0
- **OpenAI Whisper**: MIT
- **LangChain**: MIT
- **FFmpeg**: LGPL/GPL
- **Ollama**: MIT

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

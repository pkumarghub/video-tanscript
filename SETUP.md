# Setup Guide

Detailed setup instructions for the Video Transcription Tool.

## Prerequisites

Before installing the application, ensure you have:

- **Python 3.10 or higher**
- **pip** (Python package manager)
- **Administrator/sudo access** (for installing system dependencies)

## Step-by-Step Setup

### 1. Install FFmpeg

FFmpeg is required for video and audio processing.

#### Windows

**Option 1: Using winget (recommended)**
```bash
winget install ffmpeg
```

**Option 2: Manual installation**
1. Download FFmpeg from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract the archive
3. Add the `bin` folder to your system PATH
4. Restart your terminal

**Verify installation:**
```bash
ffmpeg -version
ffprobe -version
```

#### macOS

**Using Homebrew:**
```bash
brew install ffmpeg
```

**Verify installation:**
```bash
ffmpeg -version
ffprobe -version
```

#### Linux

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Fedora:**
```bash
sudo dnf install ffmpeg
```

**Arch Linux:**
```bash
sudo pacman -S ffmpeg
```

**Verify installation:**
```bash
ffmpeg -version
ffprobe -version
```

### 2. Set Up Python Environment

#### Create Virtual Environment (Recommended)

**Windows:**
```bash
cd d:\Python\video-transcript
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
cd /path/to/video-transcript
python3 -m venv venv
source venv/bin/activate
```

#### Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- Streamlit (UI framework)
- OpenAI Whisper (transcription)
- LangChain (LLM orchestration)
- PyTorch (required by Whisper)
- Other supporting libraries

**Note:** The first installation may take several minutes as PyTorch is a large package.

### 3. Optional: Install Ollama (for AI Enhancement)

Ollama enables local LLM-based transcript enhancement.

#### Install Ollama

**Windows/macOS/Linux:**
1. Visit [ollama.ai](https://ollama.ai)
2. Download and install for your platform
3. Verify installation:
```bash
ollama --version
```

#### Pull a Model

```bash
# Recommended: Llama 3.2 (fast and accurate)
ollama pull llama3.2

# Alternatives:
ollama pull mistral
ollama pull phi3
```

#### Enable Enhancement in Config

Edit `src/config.py`:
```python
ENABLE_LLM_ENHANCEMENT = True
LLM_MODEL = "llama3.2"  # or your chosen model
```

### 4. Verify Installation

Run a quick test to ensure everything is set up correctly:

```bash
# Check Python version
python --version

# Check installed packages
pip list | grep -E "streamlit|whisper|langchain|torch"

# Check FFmpeg
ffmpeg -version
ffprobe -version

# Check Ollama (if installed)
ollama list
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application should open in your default web browser at `http://localhost:8501`

## Troubleshooting

### FFmpeg Not Found

**Error:** `FFmpeg is not installed or not found in PATH`

**Solution:**
1. Verify FFmpeg is installed: `ffmpeg -version`
2. If not installed, follow Step 1 above
3. If installed but not found, add to PATH:
   - **Windows:** Add FFmpeg `bin` folder to System Environment Variables
   - **macOS/Linux:** Add to `.bashrc` or `.zshrc`: `export PATH="/path/to/ffmpeg/bin:$PATH"`

### PyTorch Installation Issues

**Error:** PyTorch installation fails or takes too long

**Solution:**
```bash
# Install PyTorch separately first
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Then install other dependencies
pip install -r requirements.txt
```

### Streamlit Not Found

**Error:** `streamlit: command not found`

**Solution:**
```bash
# Ensure virtual environment is activated
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Reinstall Streamlit
pip install streamlit
```

### Ollama Connection Error

**Error:** `Ollama not available` or enhancement fails

**Solution:**
1. Ensure Ollama is running: `ollama list`
2. Pull the model: `ollama pull llama3.2`
3. Restart the application

### Out of Memory During Transcription

**Error:** Out of memory or system freeze

**Solution:**
1. Use a smaller Whisper model (`tiny` or `base`)
2. Close other applications
3. Process shorter videos
4. Upgrade system RAM if possible

## Hardware Recommendations

### Minimum Requirements
- **CPU:** Dual-core processor
- **RAM:** 4GB
- **Storage:** 2GB free space
- **Whisper Model:** `tiny` or `base`

### Recommended Requirements
- **CPU:** Quad-core processor or better
- **RAM:** 8GB or more
- **GPU:** NVIDIA GPU with CUDA support (optional, for faster transcription)
- **Storage:** 5GB free space
- **Whisper Model:** `base` or `small`

### Optimal Setup
- **CPU:** 8+ cores
- **RAM:** 16GB or more
- **GPU:** NVIDIA GPU with 6GB+ VRAM
- **Storage:** 10GB+ free space
- **Whisper Model:** `medium` or `large`

## Next Steps

Once setup is complete:
1. Read the [README.md](README.md) for usage instructions
2. Try transcribing a short test video
3. Experiment with different Whisper model sizes
4. Optional: Enable AI enhancement with Ollama

## Getting Help

If you encounter issues not covered here:
1. Check the error message carefully
2. Verify all dependencies are installed
3. Ensure you're using Python 3.10+
4. Try with a fresh virtual environment

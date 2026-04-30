<div align="center">

<!-- SUGGESTION: Replace this placeholder with a sleek, high-quality banner image of your application UI -->
![Project Banner Placeholder](https://via.placeholder.com/1200x400/0f172a/38bdf8?text=YouTube+Video+Downloader)

# ⚡ YouTube Video Downloader

*A high-performance, Material Design desktop application and CLI tool engineered for extracting and muxing high-fidelity multimedia streams.*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/GUI-Flet-00BCD4?style=flat-square)](https://flet.dev/)
[![Typer](https://img.shields.io/badge/CLI-Typer-009688?style=flat-square)](https://typer.tiangolo.com/)
[![yt-dlp](https://img.shields.io/badge/Engine-yt--dlp-FF0000?style=flat-square)](https://github.com/yt-dlp/yt-dlp)
[![FFmpeg](https://img.shields.io/badge/Muxing-FFmpeg-007808?style=flat-square)](https://ffmpeg.org/)

</div>

---

## 📖 Overview

**YouTube Video Downloader** is a robust cross-platform utility that abstracts the complexities of media extraction. It provides both a rich Material Design Graphical User Interface (powered by Flet) and a lightning-fast Command Line Interface (powered by Typer).

Unlike basic downloaders that settle for low-resolution pre-muxed files, this tool is designed to fetch the absolute highest quality streams available (e.g., 4K HDR, 1080p60) and mathematically lossless audio tracks, combining them client-side utilizing FFmpeg.

## ✨ Key Features

- **Dual Interfaces**: Choose between a polished, responsive desktop GUI and a scriptable CLI.
- **Maximum Fidelity**: Bypasses YouTube's pre-muxed 720p limit by independently downloading high-bitrate DASH video and audio streams.
- **Intelligent Format Selection**: Automatically prioritizes modern, efficient codecs (VP9, AV1, Opus) over legacy formats (H.264, AAC) when appropriate.
- **Automated Muxing**: Seamlessly integrates with FFmpeg to interleave disparate video and audio tracks into universally compatible containers (`.mp4`, `.mkv`).
- **Developer-Centric**: Built with modularity in mind, featuring rigorous linting (`ruff`), testing capabilities (`pytest`), and easy bootstrapping via a comprehensive `Makefile`.

---

## 🏗️ Technical Architecture

The core of the application relies on an event-driven architecture that orchestrates network extraction and local post-processing.

```mermaid
graph TD
    subgraph Client Interfaces
        CLI[Typer CLI]
        GUI[Flet GUI]
    end

    subgraph Core Engine
        Engine[yt-dlp Wrapper]
        Manifest[Manifest Extractor]
    end

    subgraph YouTube CDN
        DASH_V[DASH Video Stream<br/>VP9 / AV1 / H.264]
        DASH_A[DASH Audio Stream<br/>Opus / AAC]
    end

    subgraph Post-Processing
        FFmpeg{FFmpeg Muxer}
        Container[Final MKV/MP4]
    end

    CLI -->|Command| Engine
    GUI -->|Event| Engine
    Engine -->|Fetch| Manifest
    Manifest -->|Select Best| DASH_V
    Manifest -->|Select Best| DASH_A
    DASH_V -->|Download Chunked| FFmpeg
    DASH_A -->|Download Chunked| FFmpeg
    FFmpeg -->|Interleave streams<br/>without re-encoding| Container
```

## 🔬 Deep Dive: The Download Process

### 1. The Extraction Engine (`yt-dlp`)
At its core, the application leverages `yt-dlp` as its network extraction engine. When a URL is provided, the engine doesn't just download a file; it acts as a headless client. It negotiates with YouTube's API, solves dynamic cipher challenges, bypasses initial throttling mechanisms, and retrieves the complete streaming manifest (DASH/HLS).

### 2. DASH Streams & High-Resolution Challenges
YouTube does not host pre-packaged video files for resolutions above 720p (or 1080p in some legacy cases) with audio included. Instead, it uses **DASH (Dynamic Adaptive Streaming over HTTP)**. 
- The video track (e.g., 4K 60fps) and the audio track (e.g., 256kbps) are stored on completely separate CDN nodes.
- Our engine identifies the optimal distinct tracks based on your quality parameters.

### 3. Codec Negotiation
The tool attempts to pull the most mathematically efficient codecs to save disk space while preserving visual fidelity:
- **Video**: Prioritizes **AV1** (highest efficiency) or **VP9** (excellent quality, widely supported) over legacy **H.264 (AVC)**.
- **Audio**: Prioritizes **Opus** (superior psychoacoustic model) over **AAC** or **M4A**.

### 4. The Role of FFmpeg (Muxing)
Because the high-fidelity video and audio arrive as separate binary streams, **FFmpeg** is critical. Once both streams are cached locally, FFmpeg acts as a **Muxer** (Multiplexer). It mathematically interleaves the video frames and audio samples into a single container format (`.mkv` or `.mp4`) **without re-encoding**. This means the process is incredibly fast and incurs zero generational quality loss.

---

## 🚀 Installation & Setup

### Prerequisites

You must have **Python 3.10+** and **FFmpeg** installed on your system.

**Installing FFmpeg:**
```bash
# macOS (using Homebrew)
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# Windows (using Scoop)
scoop install ffmpeg
```

### Quick Start

The project uses a `Makefile` to simplify environment bootstrapping.

```bash
# Clone the repository
git clone https://github.com/yourusername/youtube-video-downloader.git
cd youtube-video-downloader

# Bootstrap the environment and launch the GUI
make run
```
*Note: On the first run, the Makefile automatically creates an isolated virtual environment (`.venv`) and installs all required dependencies from `pyproject.toml`.*

---

## 💻 Usage Guide

### Desktop Application (GUI)

Launch the Material Design interface:
```bash
make run
```

<!-- SUGGESTION: Insert a screenshot of the Flet GUI here -->
> **📸 Suggested Screenshot**: Place an image of your clean, responsive Flet interface right here showing a download in progress with a visible progress bar.
> `![GUI Screenshot](docs/images/gui_screenshot.png)`

### Command Line Interface (CLI)

The CLI is perfect for scripting, batch jobs, or rapid downloads without leaving your terminal.

```bash
# Download the best available video/audio combined quality (up to 1080p)
make cli ARGS="https://youtu.be/VIDEO_ID --quality 1080p"

# Extract audio only and encode to MP3 at a specific bitrate
make cli ARGS="https://youtu.be/VIDEO_ID --audio --quality 192k"

# Define a custom output directory
make cli ARGS="https://youtu.be/VIDEO_ID --out ~/Downloads/Media"

# View all available CLI arguments and options
make cli ARGS="--help"
```

---

## 🛠️ Development & Contributing

This project relies on modern Python tooling, including `ruff` for extremely fast linting and formatting, and `pytest` for unit testing.

| Command | Description |
|---|---|
| `make run` | Launches the GUI application (default target). |
| `make cli ARGS="..."` | Executes the CLI entrypoint. |
| `make test` | Runs the test suite via `pytest`. |
| `make lint` | Runs `ruff` to check for formatting and linting errors. |
| `make clean` | Purges the `.venv` and all cache directories (`.pytest_cache`, `__pycache__`). |

### Architecture Principles for Contributors
- **Strict Separation of Concerns**: Ensure `core` logic (`downloader.py`, `ffmpeg_check.py`) remains completely decoupled from `ui` (Flet) and `cli.py` (Typer).
- **Type Hinting**: All new functions must include robust type hints for better developer experience and tooling support.

---

<div align="center">
Made with 🧠 and ☕ by <a href="https://github.com/yourusername">Esteban Alvarado</a>.
<br>
Released under the MIT License.
</div>

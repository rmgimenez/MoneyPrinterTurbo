<div align="center">

# MoneyPrinterTurbo 💸

### All-in-One AI Short Video Generator (Enhanced Fork)

Turn a **niche** or **topic** into a ready-to-post HD short video—complete with viral topic ideas, script, voiceover, matched footage, subtitles, background music, and SEO publishing copy for **TikTok, Kwai, YouTube Shorts, and Instagram**.

[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](#system-requirements)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**English** | [简体中文](README-zh.md) | [日本語](README-ja.md) | [Domain Glossary](GLOSSARY.md) | [Upstream Project](https://github.com/harry0703/MoneyPrinterTurbo)

</div>

---

## What's New in This Fork ✨

Built on top of [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo), this fork streamlines day-to-day short-form video creation and publishing:

- **💡 Persistent Idea Bank (`Ideias` tab)** — Enter a **Niche** and optional format angle (*Mixed, Quick Tip, Curiosity, Myth vs Truth, Top 3, Common Mistake, Short Story*) to generate batches of **5–10 video ideas** with attention-grabbing opening hooks. Ideas are saved locally (`storage/ideas/idea_bank.json`) with `New` / `Used` status, recent niche shortcuts, automatic deduplication against saved Ideas and existing Video Library tasks, and 1-click **"Use this topic"** handoff to the generator.
- **🎬 Dedicated Video Library (`Biblioteca de Vídeos` tab)** — Top-level catalog view listing every **Task** with ready-to-post **Final Videos** (newest first, searchable, 6 per page). Each card shows the video player and download button side-by-side with copy-ready texts, collapsible script, and permanent **Task Deletion** with 2-step confirmation.
- **📈 Automatic SEO Description & Hashtags** — Every generated video automatically gets a universal, SEO-optimized **Title** (≤ 100 chars, ideal for YouTube Shorts) and **Description + up to 5 Hashtags** (ready to paste into TikTok, Kwai, YouTube Shorts, and Instagram). Both are displayed in 1-click copy blocks, regenerable on demand, and saved alongside the video (`seo_description.txt` / `seo_description.json`).
- **🏷️ Descriptive Download Names** — Downloaded videos (`.mp4`) and SEO text files (`.txt`) automatically use clean, accent-free, hyphenated filenames (e.g. `healthy-breakfast-in-5-minutes.mp4` and `healthy-breakfast-in-5-minutes.txt`), derived in priority order from **SEO Title → Task Topic → First Script Sentence**.
- **🔌 OpenCode Go & OpenCode Local CLI Providers** — Native support for **OpenCode Go** (`opencode_go`, `https://opencode.ai/zen/go/v1` with automatic `x-opencode-session` header) as well as headless **OpenCode Local CLI** (`opencode`).

---

## Screenshots 🖥️

<h4 align="center">WebUI</h4>

![](docs/webui-en.jpg)

<h4 align="center">REST API</h4>

![](docs/api.jpg)

---

## Core Features 🎯

### Creation & Ideation Workflows
- **WebUI, REST API, and CLI** workflows for interactive creation or batch automation
- **Top-level navigation** switching cleanly between **Generate Video**, **Ideas**, and **Video Library**
- End-to-end pipeline from topic to script, voiceover, stock/AI footage, subtitles, background music, final HD render, and SEO publishing copy
- Batch output variants, task progress tracking, and configuration preset import/export

### LLM Providers
- **OpenCode Go** (`opencode_go`) and **OpenCode Local CLI** (`opencode`)
- **OpenAI**, **Anthropic Claude**, **Google Gemini**, **DeepSeek**, **Kimi / Moonshot AI**, **Alibaba Cloud Qwen**, **Microsoft Azure OpenAI**, **ByteDance VolcEngine Ark**, **xAI Grok**, **MiniMax**, **Groq**, **OpenRouter**, **Ollama** (local), **LiteLLM**, **OneAPI**, **Claude Code**, **OpenAI Codex**, and more

### Video & Image Footage
- **Free stock footage** from [Pexels](https://www.pexels.com/api/), [Pixabay](https://pixabay.com/api/docs/), and [Coverr](https://coverr.co/developers)
- **Local images and videos** with static or slow-zoom motion
- **AI video & image sources** including OpenAI-compatible text-to-image (or local SDXL), WaveSpeed AI, Volcano Engine Seedance, OFox, MuAPI, Metaso MiniMax H3, and more
- Configurable clip duration, playback speed, transitions, crop-to-fill or letterbox fitting, and random or sequential clip ordering

### Voiceover, Subtitles & Background Music
- **Edge TTS (free, no API key required)** plus Azure Speech, ElevenLabs, Google Gemini, SiliconFlow, MiniMax, Fish Audio, Kokoro, Chatterbox, and VoxCPM voice cloning
- **Subtitles** via fast TTS timestamps (`edge`) or local `faster-whisper` transcription (`whisper`), with sentence or word-by-word display and full font/color/outline/animation controls
- Built-in background music library (`resource/songs`), custom music upload, or AI-generated music via Sonilo / ElevenLabs

### Output & Publishing
- Portrait `9:16 (1080×1920)`, landscape `16:9 (1920×1080)`, and square `1:1 (1080×1080)`
- Automatic SEO Title + Description + up to 5 Hashtags with 1-click copy and paired `.mp4` / `.txt` downloads
- Optional cross-platform auto-upload to TikTok, Instagram, and YouTube Shorts via Upload-Post

---

## System Requirements 📦

- **OS:** Windows 10+, macOS 11+, or mainstream Linux
- **Python:** 3.11+ (Python 3.11 recommended)
- **GPU:** Optional (CPU + RAM are sufficient for cloud LLMs, Edge TTS, and stock footage; a GPU accelerates local `faster-whisper` transcription and heavy batch rendering)

| Resource | Minimum | Recommended | Optimal |
| --- | --- | --- | --- |
| CPU | 4 cores | 6–8 cores | 8+ cores |
| RAM | 4 GB | 8 GB | 16+ GB |
| GPU | Not required | 4+ GB VRAM | 8+ GB VRAM |

---

## Quick Start 🚀

### 1. Clone & Install with `uv` (Recommended)

> On Windows, clone into a path without spaces or non-ASCII characters (e.g. `C:\dev\moneyprinter`).

```shell
git clone https://github.com/rmgimenez/MoneyPrinterTurbo.git
cd MoneyPrinterTurbo
uv python install 3.11
uv sync --frozen
```

<details>
<summary>Alternative: install with standard venv + pip</summary>

```shell
python3.11 -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

</details>

### 2. Configure API Keys

Copy `config.example.toml` to `config.toml` (or let the app create it on first launch — `config.toml` is gitignored so your keys stay local):

```toml
[app]
# LLM provider (example: OpenCode Go)
llm_provider = "opencode_go"
opencode_go_api_key = "your-opencode-go-key"
opencode_go_base_url = "https://opencode.ai/zen/go/v1"
opencode_go_model_name = "deepseek-v4.1-flash"

# Free stock footage (https://www.pexels.com/api/)
video_source = "pexels"
pexels_api_keys = ["your-pexels-api-key"]

# Subtitles ("edge" is fast & free; "whisper" uses local faster-whisper)
subtitle_provider = "edge"
```

You can also configure any provider directly in the WebUI under **Settings**.

### 3. Launch the WebUI 🌐

**Windows:**
```powershell
.\webui.bat
```

**macOS / Linux:**
```shell
sh webui.sh
```

Open **http://127.0.0.1:8501** in your browser.
To expose the WebUI on your LAN, set `MPT_WEBUI_HOST=0.0.0.0` before launching.

### 4. Other Run Modes

- **REST API Server** (Swagger docs at `http://127.0.0.1:8080/docs`):
  ```shell
  uv run python main.py
  ```
- **Pure CLI Mode** (headless video generation):
  ```shell
  uv run python cli.py --video-subject "How AI is changing everyday life"
  ```
  Run `uv run python cli.py --help` for all options, including `--batch-file` for sequential JSON/JSONL batch runs.
- **Docker**:
  ```shell
  cp config.example.toml config.toml
  docker compose up
  ```

---

## Subtitles, Music & Fonts 🎙️

- **Subtitle Modes (`subtitle_provider`)**:
  - `edge` *(default)*: uses TTS timestamps, fast and requires no GPU.
  - `whisper`: uses local `faster-whisper` (`large-v3` by default, or set `model_size = "large-v3-turbo"` under `[whisper]` in `config.toml` for a smaller/faster model).
- **Background Music:** Stored in `resource/songs/` (you can add or remove tracks freely).
- **Subtitle Fonts:** Stored in `resource/fonts/` (add your own `.ttf`/`.otf`/`.ttc` files here).

---

## Troubleshooting 🤔

<details>
<summary>RuntimeError: No ffmpeg exe could be found</summary>

FFmpeg is normally detected automatically via `imageio-ffmpeg` or your system `PATH`. If detection fails, download FFmpeg from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) and set `ffmpeg_path` in `config.toml`:

```toml
[app]
ffmpeg_path = "C:\\path\\to\\ffmpeg.exe"
```

</details>

<details>
<summary>OSError: [Errno 24] Too many open files (macOS / Linux)</summary>

Increase your shell's open-file limit before launching:

```shell
ulimit -n 10240
```

</details>

<details>
<summary>Whisper model download failed</summary>

Download `faster-whisper-large-v3` manually from [Hugging Face](https://huggingface.co/Systran/faster-whisper-large-v3) and place the extracted directory at `models/whisper-large-v3/` in the project root.

</details>

---

## Documentation & Credits 📝

- **Domain Glossary:** See [GLOSSARY.md](GLOSSARY.md) for canonical project terminology (**Task**, **Final Video**, **Video Library**, **SEO Description**, **Download Name**, **Niche**, **Idea**, **Idea Bank**).
- **Upstream Project:** Forked from [harry0703/MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo).
- **License:** See [LICENSE](LICENSE).

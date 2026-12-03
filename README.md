<div align="center">

<img src="docs/images/aagron_logo.png" alt="Aagron Campus Logo" height="64" />

# Aagron Smart Board — AI Tutorial Video Studio

**Generate full 10-minute animated whiteboard & blackboard tutorial videos locally in ~2.5 minutes.**  
*Powered by Manim, 2,400+ Lucide Vector Doodles, Free Edge Neural TTS (EN/HI), Multi-Provider LLM APIs & a Built-in Local Web Studio.*

<p align="center">
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" /></a>
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Node.js-18%2B-339933?style=for-the-badge&logo=nodedotjs&logoColor=white" alt="Node.js 18+" /></a>
  <a href="#-mode-1--local-web-studio-ui"><img src="https://img.shields.io/badge/FastAPI-Web_Studio-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="#-how-10-minute-videos-render-in-25-minutes"><img src="https://img.shields.io/badge/Render_Speed-10m_in_2.5m-F97316?style=for-the-badge&logo=lightning&logoColor=white" alt="Render Speed" /></a>
  <a href="#-llm-api-configuration"><img src="https://img.shields.io/badge/LLM-Gemini_%7C_OpenAI_%7C_Groq_%7C_Ollama-8B5CF6?style=for-the-badge" alt="LLM Providers" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="#-live-demo">Live Demo</a> &nbsp;•&nbsp;
  <a href="#-key-capabilities">Capabilities</a> &nbsp;•&nbsp;
  <a href="#%EF%B8%8F-system-architecture">Architecture</a> &nbsp;•&nbsp;
  <a href="#-end-to-end-workflow">Workflow</a> &nbsp;•&nbsp;
  <a href="#-quick-start">Quick Start</a> &nbsp;•&nbsp;
  <a href="#%EF%B8%8F-usage-modes">Web UI / API / CLI</a> &nbsp;•&nbsp;
  <a href="#-benchmarks">Benchmarks</a>
</p>

---

### 🎬 Live Output Preview

<img src="docs/images/demo_preview.gif" alt="Aagron Smart Board Live Whiteboard Animation Preview" width="820" style="border-radius: 12px;" />

<br/>

[![Watch Full Audio Preview MP4](https://img.shields.io/badge/▶_Watch_Audio_Demo_Video_(MP4_%7C_763_KB)-EA580C?style=for-the-badge)](docs/demo_indus_preview.mp4)
&nbsp;
[![Explore REST API Docs](https://img.shields.io/badge/⚡_Local_Web_Studio-127.0.0.1:8000-0284C7?style=for-the-badge)](#-mode-1--local-web-studio-ui)

</div>

---

## ✨ Key Capabilities

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧠 Any Topic via Multi-Provider LLM API</h3>
      Connect <b>Google Gemini</b>, <b>OpenAI</b>, <b>Groq</b>, <b>OpenRouter</b>, or local <b>Ollama</b> to generate structured multi-chapter curriculums for any subject — coding, science, math, history, or business — with automatic offline fallback.
    </td>
    <td width="50%" valign="top">
      <h3>⚡ 10-Minute Videos in ~2.5 Minutes</h3>
      Parallel batch TTS, brisk animation pacing, RAM-budgeted multi-core Manim workers, and FFmpeg hardware <code>tpad</code> freeze-frame offloading deliver <b>3.5×–4× faster</b> rendering even on 6 GB RAM laptops.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎨 2,400+ Crisp Vector Line-Art Doodles</h3>
      Powered by MIT-licensed <b>Lucide SVG</b> line-art icons rendered with smooth whiteboard marker strokes — zero messy mouse scribbles, zero copyright issues.
    </td>
    <td width="50%" valign="top">
      <h3>🎙️ Free Neural Voiceover & Zero Drift</h3>
      Uses <b>Microsoft Edge Neural TTS</b> in <b>English</b> & <b>Hindi</b> with zero API key needed. Every chapter is scene-locked and losslessly concatenated with <b>≤ 0.04s drift</b> plus auto-generated <code>.srt</code> subtitles.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🖥️ Built-in Local Web Studio + REST API</h3>
      Launch a dark-mode browser dashboard at <code>localhost:8000</code> with live render logs, in-browser HTML5 video playback, custom JSON editor, video library, and interactive Swagger docs at <code>/docs</code>.
    </td>
    <td width="50%" valign="top">
      <h3>🏷️ Brand-Ready Themes & Watermark</h3>
      Switch seamlessly between <b>Whiteboard</b> and <b>Blackboard</b> themes with an auto-aligned, collision-free transparent corner watermark badge.
    </td>
  </tr>
</table>

---

## 🖼️ Rendered Chapter Gallery

*Frames extracted directly from a 10-chapter (9.28-minute) history tutorial rendered in **2.54 minutes** (`--quality fast`, 720p/24fps):*

| Chapter 1 — Archaeological Discovery | Chapter 3 — The Great Bath | Chapter 10 — Living Legacy |
| :---: | :---: | :---: |
| <img src="docs/images/ch1_discovery.png" alt="Chapter 1 Frame" width="100%"/> | <img src="docs/images/ch3_great_bath.png" alt="Chapter 3 Frame" width="100%"/> | <img src="docs/images/ch10_legacy.png" alt="Chapter 10 Frame" width="100%"/> |
| *Curiosity Hook + Shovel Vector* | *Bitumen Waterproofing + Bath & Waves* | *Star Summary Badge + Crown* |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    classDef ui fill:#0f172a,stroke:#38bdf8,stroke-width:2px,color:#f8fafc
    classDef plan fill:#1e1b4b,stroke:#818cf8,stroke-width:2px,color:#f8fafc
    classDef asset fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#f8fafc
    classDef engine fill:#431407,stroke:#fb923c,stroke-width:2px,color:#f8fafc
    classDef out fill:#14532d,stroke:#22c55e,stroke-width:2px,color:#f8fafc

    subgraph Interfaces["1. Entry Points"]
        UI["Local Web Studio UI<br/>http://127.0.0.1:8000"]:::ui
        API["FastAPI REST Server<br/>/api/generate & /docs"]:::ui
        CLI["Unified CLI<br/>smart_board/cli.py"]:::ui
    end

    subgraph Planning["2. Two-Pass AI Director"]
        LLM["Multi-Provider LLM Client<br/>Gemini / OpenAI / Groq / Ollama"]:::plan
        KB["Built-in Curriculum KB<br/>& Offline Template Fallback"]:::plan
        DIR["Pass 1: Master Director<br/>N-Chapter Outline & Archetypes"]:::plan
        WRITER["Pass 2: Scene Writer<br/>Per-Chapter Narration & Board Actions"]:::plan
    end

    subgraph Assets["3. Parallel Asset Synthesis"]
        TTS["Batch Edge Neural TTS<br/>ThreadPoolExecutor (EN / HI)"]:::asset
        LUCIDE["Vector Doodle Resolver<br/>2,400+ Lucide SVG Icons"]:::asset
        WM["Transparent Brand Watermark<br/>Collision-Safe Corner Badge"]:::asset
    end

    subgraph Engine["4. Multi-Core Render & Zero-Drift Sync"]
        POOL["ProcessPoolExecutor<br/>3 Workers (720p Fast) / 2 Workers (1080p HD)"]:::engine
        MANIM["Manim SmartBoardTeachingScene<br/>Brisk Pacing + 1s Static Cap"]:::engine
        TPAD["FFmpeg Hardware tpad Muxer<br/>Instant Freeze-Frame Padding"]:::engine
        CONCAT["Lossless FFmpeg Concat<br/>-c copy (0.00s Drift)"]:::engine
    end

    subgraph Output["5. Final Deliverables"]
        MP4["Master Tutorial Video (.mp4)"]:::out
        SRT["Synchronized Subtitles (.srt)"]:::out
    end

    UI --> API --> CLI
    CLI --> DIR
    LLM -.-> DIR
    KB -.-> DIR
    DIR --> WRITER
    WRITER --> TTS
    WRITER --> LUCIDE
    TTS --> POOL
    LUCIDE --> POOL
    WM --> MANIM
    POOL --> MANIM --> TPAD --> CONCAT
    CONCAT --> MP4
    TTS --> SRT
```

---

## 🔄 End-to-End Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as User (Web UI / API / CLI)
    participant App as FastAPI / CLI
    participant Director as TwoPassDirector + LLM API
    participant TTS as Edge Neural TTS (ThreadPool)
    participant Workers as Manim Workers (ProcessPool)
    participant FFmpeg as SyncManager (FFmpeg)

    User->>App: Submit Topic, Duration, Language, Theme, API Key
    App->>Director: Pass 1 — Generate N-Chapter Outline
    alt LLM API Key Configured
        Director->>Director: Call Gemini / OpenAI / Groq / Ollama (JSON Mode)
    else Offline Mode
        Director->>Director: Match Built-in KB or Universal Fallback
    end
    Director->>Director: Pass 2 — Author Narration & Safe Board Actions per Chapter

    App->>TTS: Batch-Synthesize all N Audio Tracks Concurrently
    TTS-->>App: Return MP3s + Exact FFprobe Durations (~0.4s total)

    par Worker 1 (Ch 1, 4, 7, 10)
        App->>Workers: Render Vector Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    and Worker 2 (Ch 2, 5, 8)
        App->>Workers: Render Vector Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    and Worker 3 (Ch 3, 6, 9)
        App->>Workers: Render Vector Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    end

    Workers-->>App: All N Scene-Locked Clips Ready
    App->>FFmpeg: Lossless Stream-Copy Concat + Master SRT Generation
    FFmpeg-->>User: Deliver Master MP4 + SRT (~2.5 mins for 10-min video)
```

---

## ⚡ How 10-Minute Videos Render in ~2.5 Minutes

```mermaid
flowchart LR
    classDef step fill:#1e293b,stroke:#f97316,stroke-width:2px,color:#f8fafc
    classDef res fill:#14532d,stroke:#22c55e,stroke-width:2px,color:#f8fafc

    A["1. Parallel TTS<br/>ThreadPoolExecutor<br/>0.43s for 10 chapters"]:::step -->
    B["2. Brisk Pacing<br/>1.2s–1.8s per stroke<br/>Natural teaching speed"]:::step -->
    C["3. tpad Offloading<br/>Manim renders 1s idle max<br/>FFmpeg clones rest in 0.1s"]:::step -->
    D["4. RAM-Safe Workers<br/>3 Parallel Workers (720p)<br/>OPENBLAS_NUM_THREADS=1"]:::step -->
    E["Result: 2.54 min<br/>for 9.3–10 min video"]:::res
```

### 📊 Benchmarks

*Measured on Windows 11 (12-Core CPU, 6 GB Physical RAM, software `libx264 -preset ultrafast`):*

| Metric | Standard Sequential Pipeline | Accelerated Studio (`--quality fast`) | Speedup |
| :--- | :---: | :---: | :---: |
| **10-Chapter Neural TTS** | ~30–40 s | **0.43 s** | **~70×** |
| **Static Hold Frames / Chapter** | ~1,200 Cairo frames | **FFmpeg `tpad` (~0.1 s)** | **Instant** |
| **Full 10-Chapter Render Time** | ~8–10+ min | **152.66 s (2.54 min)** | **~3.5×** |
| **Final Video Duration** | ~9.3 min | **556.97 s (9.28 min)** | Full Lesson |
| **Master File Size (720p H.264)** | ~45 MB | **15.75 MB** | **~65% smaller** |
| **Cumulative Audio-Video Drift** | Noticeable | **0.0413 s** | **Zero Drift** |

---

## 🚀 Quick Start

### Prerequisites
Make sure these three tools are installed and available in your system `PATH`:
1. **Python 3.10+** (`python --version`)
2. **Node.js 18+** (`node --version`) — required for Edge Neural TTS & Lucide vector icons
3. **FFmpeg** (`ffmpeg -version`)

### 1. Clone & Install Dependencies

**Windows (PowerShell):**
```powershell
git clone https://github.com/adityatiwaryman7/Video-Generation-software.git
cd Video-Generation-software

# Python virtual environment
python -m venv .venv_smartboard
.\.venv_smartboard\Scripts\Activate.ps1
pip install -r requirements.txt

# Node.js dependencies (Edge-TTS + 2,400+ Lucide SVG icons)
cd lib
npm install
cd ..
```

**macOS / Linux:**
```bash
git clone https://github.com/adityatiwaryman7/Video-Generation-software.git
cd Video-Generation-software

python3 -m venv .venv_smartboard
source .venv_smartboard/bin/activate
pip install -r requirements.txt

cd lib && npm install && cd ..
```

### 2. LLM API Configuration

Copy `.env.example` to `.env` and add **any one** LLM API key so the engine can write bespoke, multi-chapter tutorials on **any topic**:

```env
# Option 1 — Google Gemini API (Recommended: fast + generous free tier at aistudio.google.com)
GEMINI_API_KEY=AIzaSy...

# Option 2 — OpenAI API
OPENAI_API_KEY=sk-...

# Option 3 — Groq / OpenRouter / Local Ollama (OpenAI-compatible)
OPENAI_API_KEY=gsk_...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile
```

> [!TIP]
> **Voiceover (Microsoft Edge Neural TTS) is 100% free and requires no API key.** Even without an LLM key in `.env`, the engine works offline using its built-in curriculums and universal fallback templates.

---

## 🖥️ Usage Modes

### Mode 1 — Local Web Studio UI

Start the local browser dashboard with one command:

```powershell
# Windows
.\start_web_ui.ps1

# macOS / Linux
chmod +x start_web_ui.sh && ./start_web_ui.sh
```

Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser:
1. Enter **any topic** (e.g., `"Docker Containers for Beginners"`, `"Stock Market Basics"`, `"Class 10 Trigonometry"`).
2. Select **Duration** (`1m`–`10m`), **Language** (`English` / `Hindi`), **Theme** (`Whiteboard` / `Blackboard`), and **Quality** (`Fast 720p` / `HD 1080p`).
3. Choose your **LLM Provider** (or leave `Auto` to read `.env`) and click **🚀 Generate Tutorial Video**.
4. Monitor live render logs, preview directly in the built-in HTML5 player, and download `.mp4` + `.srt`.

---

### Mode 2 — REST API Integration

Interactive Swagger API documentation is served automatically at **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**.

```bash
# 1. Start a video generation job
curl -X POST http://127.0.0.1:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "How REST APIs Work",
    "duration": 5,
    "lang": "en",
    "theme": "whiteboard",
    "quality": "fast",
    "provider": "gemini"
  }'

# 2. Poll live job status & logs
curl http://127.0.0.1:8000/api/jobs/<job_id>

# 3. List & download generated videos
curl http://127.0.0.1:8000/api/videos
```

---

### Mode 3 — Command-Line Interface (CLI)

```powershell
# Generate any 10-minute tutorial via Gemini API (~2.5 minutes)
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --topic "Introduction to Machine Learning" `
  --duration 10 `
  --lang en `
  --theme whiteboard `
  --quality fast `
  --provider gemini

# Generate a Hindi Blackboard lesson
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --topic "Photosynthesis" `
  --duration 5 `
  --lang hi `
  --theme blackboard `
  --quality fast

# Render an exact Custom JSON lesson
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --lesson smart_board/lessons/biology_digestive_system_en.json `
  --theme whiteboard
```

---

## 📚 Deep Reference

<details>
<summary><b>🔧 Full CLI Flag Reference</b> (click to expand)</summary>

| Flag | Values | Default | Description |
| :--- | :--- | :---: | :--- |
| `--topic` | Any string | — | Tutorial topic title (invokes Multi-Scene Orchestrator) |
| `--lesson` | Path to `.json` | — | Render a custom step-by-step JSON lesson file |
| `--duration` | `1`–`20` | `5` | Target duration in minutes (1 chapter ≈ 1 minute) |
| `--lang` | `en`, `hi` | `en` | Narration & on-board text language |
| `--theme` | `whiteboard`, `blackboard` | `whiteboard` | Board color palette |
| `--quality` | `fast`, `hd` | `fast` | `fast` = 720p/24fps (~2.5m), `hd` = 1080p/30fps |
| `--provider` | `auto`, `gemini`, `openai`, `custom`, `none` | `auto` | LLM API provider |
| `--api-key` | String | `.env` | Optional API key override |
| `--model` | String | Provider default | e.g., `gemini-2.5-flash`, `gpt-4o-mini` |
| `--base-url` | URL | — | Custom OpenAI-compatible base URL (Groq / Ollama) |
| `--subtitles` | `on`, `off` | `on` | Embed toggleable soft subtitles (`mov_text` CC) inside MP4 + `.srt` |

</details>

<details>
<summary><b>📄 Custom Lesson JSON Schema & Supported Board Actions</b> (click to expand)</summary>

Pass any custom JSON via `--lesson` or the **Custom JSON Lesson** tab in the Web UI:

```json
{
  "topicId": "python_loops_001",
  "board": "Tutorial",
  "class": "Beginner",
  "subject": "Programming",
  "topic": "Python For Loops Explained",
  "language": "en",
  "theme": "whiteboard",
  "teaching_steps": [
    {
      "step_id": "step_1",
      "narration": "A for loop repeats a block of code for every element in a sequence.",
      "board_actions": [
        { "type": "WRITE_TEXT", "text": "1. Repeating Tasks with For Loops" },
        { "type": "DRAW_DOODLE", "doodle": "code", "position": "right", "height": 4.2 }
      ]
    },
    {
      "step_id": "step_2",
      "narration": "Use range to iterate cleanly over numbers without manual counters.",
      "board_actions": [
        { "type": "WRITE_TEXT", "text": "for i in range(5): print(i)" },
        { "type": "HIGHLIGHT" },
        { "type": "BOX_FINAL_ANSWER" }
      ]
    }
  ]
}
```

**Supported `board_actions`:**
* `WRITE_TEXT` — Writes clean text in the left teaching zone (`text`, optional `font_size`, `color`).
* `DRAW_DOODLE` — Draws any of the **2,400+ Lucide vector icons** (`doodle`: e.g., `code`, `cpu`, `database`, `rocket`, `globe`, `brain`, `coins`, `castle`, `flask-conical`, `crown`; `position`: `right` / `top_right` / `bottom_right`; `height`).
* `HIGHLIGHT` — Highlights the most recent text block with a warm marker sweep.
* `BOX_FINAL_ANSWER` — Surrounds the key takeaway in an animated emphasis frame.

</details>

<details>
<summary><b>📁 Project Directory Structure</b> (click to expand)</summary>

```text
Video-Generation-software/
├── README.md                              # Documentation, diagrams & demo media
├── requirements.txt                       # Python dependencies (Manim, FastAPI, Uvicorn)
├── .env.example                           # Environment template for LLM API keys
├── start_web_ui.ps1 / start_web_ui.sh     # One-click Web Studio launchers
├── docs/
│   ├── demo_indus_preview.mp4             # 18-second audio-enabled sample clip
│   └── images/                            # Animated GIF preview, logo & chapter frames
├── lib/
│   ├── package.json                       # Node deps (msedge-tts, lucide-static)
│   └── edge-tts.js                        # Free Microsoft Edge Neural TTS bridge
└── smart_board/
    ├── cli.py                             # Unified Command-Line Interface
    ├── web/
    │   ├── server.py                      # FastAPI REST API + Static Frontend Server
    │   └── index.html                     # Local Web Studio Browser UI
    ├── planner/
    │   ├── llm_client.py                  # Multi-Provider LLM Client (Gemini/OpenAI/Groq/Ollama)
    │   └── two_pass_director.py           # Two-Pass Director & Scene Writer
    ├── compiler/
    │   ├── multi_scene_orchestrator.py    # Parallel TTS + Multi-Worker Manim Orchestrator
    │   └── compiler.py                    # Single-Lesson JSON Compiler
    ├── manim_renderer/
    │   └── board_scene.py                 # Manim Whiteboard/Blackboard Scene + Watermark
    ├── actions/
    │   └── action_registry.py             # Board Action Primitives & Styling
    ├── universal_engine/
    │   └── doodle_resolver.py             # 2,400+ Lucide SVG Icon Resolver
    ├── narration/
    │   └── speech_engine.py               # Bilingual EN/HI Normalization + Edge-TTS
    ├── synchronization/
    │   └── sync_manager.py                # FFmpeg tpad Muxer, Lossless Concat & SRT
    ├── themes/
    │   └── theme_manager.py               # Whiteboard & Blackboard Palettes
    ├── assets/                            # Transparent Watermark Badges
    ├── doodles/                           # Cached Lucide & Diagram SVGs
    ├── lessons/                           # Sample Custom JSON Lesson Files
    └── output/                            # Generated Videos (.mp4) & Subtitles (.srt)
```

</details>

<details>
<summary><b>🛠️ Troubleshooting & Customization</b> (click to expand)</summary>

| Issue | Resolution |
| :--- | :--- |
| `ffmpeg is not recognized` | Install FFmpeg, add its `bin/` folder to system `PATH`, and restart your terminal. |
| `x264 malloc failed` / Low RAM | Use `--quality fast` (720p) on machines with ≤ 8 GB RAM; worker count is auto-budgeted. |
| Edge-TTS timeout or error | Verify internet access and run `cd lib && npm install`. |
| LLM falls back to offline template | Check `GEMINI_API_KEY` or `OPENAI_API_KEY` in `.env` and review the console log. |
| Change corner watermark logo | Replace `smart_board/assets/watermark_badge.png` with your own transparent PNG (~50px height). |

</details>

---

<div align="center">

**Built with ❤️ for fast, accessible, high-quality educational video production.**  
*Licensed under the [MIT License](LICENSE).*

</div>

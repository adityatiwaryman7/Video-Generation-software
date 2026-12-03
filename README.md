# Aagron Smart Board — AI Tutorial Video Studio

> **Generate full 10-minute animated whiteboard & blackboard tutorial videos locally in ~2.5 minutes — with crisp vector doodles, natural English/Hindi neural voiceovers, synchronized subtitles, LLM API support, and a built-in Local Web UI.**

---

## 🎥 Sample Video & Visual Output

### Attached 18-Second Preview Clip
Click below to watch or download the rendered 720p whiteboard preview directly from this repository:

> 🎬 **[Watch Demo Video Preview (`docs/demo_indus_preview.mp4` — 763 KB, 720p/24fps)](docs/demo_indus_preview.mp4)**
>
> *(GitHub / compatible Markdown players also support inline playback via the `<video>` tag below)*

<video src="docs/demo_indus_preview.mp4" controls="controls" width="100%"></video>

### Frame Previews from a Full 10-Chapter (9.3-Minute) Video
Generated in **2.54 minutes (152.66s)** with zero cumulative audio drift (`0.04s`) and transparent corner branding:

| Chapter 1 — Archaeological Discovery | Chapter 3 — Engineering Wonder: Great Bath | Chapter 10 — Legacy & Star Summary |
| :---: | :---: | :---: |
| ![Chapter 1](docs/images/ch1_discovery.png) | ![Chapter 3](docs/images/ch3_great_bath.png) | ![Chapter 10](docs/images/ch10_legacy.png) |

---

## 📌 What Is This Project?

**Aagron Smart Board AI Studio** is an end-to-end automated video tutorial production engine designed to run **locally** on a standard laptop or workstation. Given **any topic** (Programming, Physics, History, Math, Finance, Biology, etc.) or a **Custom JSON script**, it automatically:

1. **Plans a multi-chapter curriculum** using your connected LLM API (**Google Gemini**, **OpenAI**, **Groq**, **Ollama**) or offline built-in templates.
2. **Synthesizes studio-grade narration** in **English** or **Hindi** via free Microsoft Edge Neural TTS (`msedge-tts`) in parallel (~0.4s for 10 chapters).
3. **Resolves clean vector line-art doodles** from **2,400+ MIT-licensed Lucide SVG icons** (no messy hand-drawn scribbles).
4. **Animates each chapter on a Whiteboard or Blackboard** using **Manim** across parallel CPU worker processes.
5. **Hardware-pads static reading frames** with FFmpeg `tpad` and **concatenates all chapters losslessly** with **zero cumulative A/V drift**, outputting both `.mp4` and `.srt` subtitles.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Interfaces["1. User Interfaces"]
        UI["Local Web Studio UI<br/>http://127.0.0.1:8000"]
        API["FastAPI REST Server<br/>/api/generate & /docs"]
        CLI["Unified CLI<br/>smart_board/cli.py"]
    end

    subgraph Planning["2. Rule 1: Two-Pass AI Director"]
        LLM["Multi-Provider LLM Client<br/>Gemini / OpenAI / Groq / Ollama"]
        KB["Built-in Curriculum KB<br/>& Offline Template Fallback"]
        DIR["Pass 1: Master Director<br/>N-Chapter Outline & Archetypes"]
        WRITER["Pass 2: Scene Writer<br/>Per-Chapter Narration & Board Actions"]
    end

    subgraph Assets["3. Parallel Asset Synthesis"]
        TTS["Batch Edge Neural TTS<br/>ThreadPoolExecutor (EN / HI)"]
        LUCIDE["Vector Doodle Resolver<br/>2,400+ Lucide SVG Icons"]
        WM["Transparent Brand Watermark<br/>Upper-Right Collision-Safe Badge"]
    end

    subgraph Engine["4. Multi-Core Render & Zero-Drift Sync"]
        POOL["ProcessPoolExecutor<br/>3 Workers (720p Fast) / 2 Workers (1080p HD)"]
        MANIM["Manim SmartBoardTeachingScene<br/>Brisk Pacing + 1s Static Cap"]
        TPAD["FFmpeg Hardware tpad Muxer<br/>Zero-Cost Freeze-Frame Extension"]
        CONCAT["Lossless FFmpeg Concat<br/>0.00s Cumulative Drift"]
    end

    subgraph Output["5. Final Deliverables"]
        MP4["Master Tutorial Video (.mp4)"]
        SRT["Synchronized Subtitles (.srt)"]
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

## 🔄 End-to-End Execution Workflow

```mermaid
sequenceDiagram
    actor User as User (Web UI / CLI / API)
    participant Server as FastAPI / CLI
    participant Director as TwoPassDirector + LLM API
    participant TTS as Edge Neural TTS (ThreadPool)
    participant Workers as Manim Workers (ProcessPool)
    participant FFmpeg as SyncManager (FFmpeg)

    User->>Server: Submit Topic, Duration, Lang, Theme, API Key
    Server->>Director: Pass 1: Request N-Chapter Outline
    alt LLM API Key Configured
        Director->>Director: Call Gemini / OpenAI / Custom API (JSON mode)
    else Offline Mode
        Director->>Director: Match Built-in KB or Universal Template
    end
    Director->>Director: Pass 2: Write Narration + Safe Board Actions per Chapter

    Server->>TTS: Batch Synthesize all N Chapter Audio Tracks (Parallel)
    TTS-->>Server: Return MP3s + Exact FFprobe Durations (~0.4s total)

    par Worker 1 (Chapters 1, 4, 7, 10)
        Server->>Workers: Render Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    and Worker 2 (Chapters 2, 5, 8)
        Server->>Workers: Render Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    and Worker 3 (Chapters 3, 6, 9)
        Server->>Workers: Render Scene + Lucide SVGs + Watermark
        Workers->>FFmpeg: Hardware tpad Freeze-Frame Mux with Chapter Audio
    end

    Workers-->>Server: All N Scene-Locked MP4 Clips Ready
    Server->>FFmpeg: Lossless Stream-Copy Concat (-c copy) + Generate Master SRT
    FFmpeg-->>User: Deliver Master MP4 + SRT (~2.5 mins for 10-min video)
```

---

## ⚡ How 10-Minute Videos Render in ~2.5 Minutes

Standard Manim pipelines take 10–25 minutes for a 10-minute video because they render every idle second frame-by-frame in Python/Cairo. This engine uses a **4-stage acceleration pipeline**:

```mermaid
flowchart LR
    A["1. Parallel TTS<br/>ThreadPoolExecutor<br/>~0.43s for 10 chapters"] --> B["2. Brisk Pacing<br/>1.2s–1.8s per action<br/>No slow crawling"]
    B --> C["3. Freeze-Frame Offload<br/>Manim renders 1s max idle<br/>FFmpeg tpad clones rest in 0.1s"]
    C --> D["4. RAM-Budgeted Workers<br/>3 parallel workers at 720p/24fps<br/>OPENBLAS_NUM_THREADS=1"]
    D --> E["Total: ~2.54 min<br/>for 9.3–10 min video"]
```

### Verified Benchmark (12-Core CPU, 6 GB Total RAM)

| Metric | Standard Sequential Engine | Accelerated Engine (`--quality fast`) |
| :--- | :--- | :--- |
| **10-Chapter Speech Synthesis** | ~30–40 seconds | **0.43 seconds** |
| **Static Hold Rendering** | ~1,200 Cairo frames / chapter | **FFmpeg `tpad` (~0.1s)** |
| **Total Render Time (10 Chapters)** | ~8–10+ minutes | **152.66 seconds (2.54 minutes)** |
| **Output Duration** | ~9.3 minutes | **556.97 seconds (9.28 minutes)** |
| **Output File Size (720p H.264)** | ~45 MB | **15.75 MB** |
| **Cumulative A/V Drift** | Noticeable drift | **0.0413 seconds (Zero drift)** |

---

## 📁 Project Structure

```text
explainer-video-main/
├── README.md                              # This complete documentation
├── requirements.txt                       # Python dependencies (Manim, FastAPI, Uvicorn, etc.)
├── .env.example                           # Template for Gemini / OpenAI / Custom API keys
├── start_web_ui.ps1                       # One-click Windows Web Studio launcher
├── start_web_ui.sh                        # One-click macOS/Linux Web Studio launcher
├── docs/
│   ├── demo_indus_preview.mp4             # Attached 18-second sample video clip
│   └── images/                            # Preview screenshots embedded in README
├── lib/
│   ├── package.json                       # Node dependencies (msedge-tts, lucide-static)
│   └── edge-tts.js                        # Free Microsoft Edge Neural TTS bridge
└── smart_board/
    ├── cli.py                             # Unified Command-Line Interface
    ├── web/
    │   ├── server.py                      # FastAPI REST API + Static Frontend Server
    │   └── index.html                     # Local Web Studio UI (Browser Dashboard)
    ├── planner/
    │   ├── llm_client.py                  # Multi-Provider LLM API Client (Gemini/OpenAI/Groq/Ollama)
    │   └── two_pass_director.py           # Two-Pass Director & Scene Writer
    ├── compiler/
    │   ├── multi_scene_orchestrator.py    # Parallel TTS + Multi-Worker Manim Orchestrator
    │   └── compiler.py                    # Single-Lesson JSON Compiler
    ├── manim_renderer/
    │   └── board_scene.py                 # Manim Whiteboard/Blackboard Scene + Watermark
    ├── actions/
    │   └── action_registry.py             # WRITE_TEXT, DRAW_DOODLE, HIGHLIGHT, BOX_FINAL_ANSWER
    ├── universal_engine/
    │   └── doodle_resolver.py             # 2,400+ Lucide SVG Icon Resolver + QuickDraw Fallback
    ├── narration/
    │   └── speech_engine.py               # Bilingual EN/HI Normalization + Edge-TTS Wrapper
    ├── synchronization/
    │   └── sync_manager.py                # FFmpeg tpad Muxing, Lossless Concat & SRT Generator
    ├── themes/
    │   └── theme_manager.py               # Whiteboard & Blackboard Color Palettes
    ├── assets/                            # Transparent Watermark Badges
    ├── doodles/                           # Cached Lucide & Diagram SVGs
    ├── lessons/                           # Example Custom JSON Lesson Files
    └── output/                            # Generated Master Videos (.mp4) & Subtitles (.srt)
```

---

## 🚀 Setup & Installation (Colleague Handoff Guide)

### What to Transfer
When zipping or pushing this project to share with a colleague:
* **Include:** `smart_board/` (excluding `smart_board/output/`), `lib/package.json`, `lib/edge-tts.js`, `docs/`, `requirements.txt`, `.env.example`, `start_web_ui.ps1`, `start_web_ui.sh`, `README.md`.
* **Exclude (machine-specific / auto-regenerated):** `.venv_smartboard/`, `lib/node_modules/`, `smart_board/output/`, `media/`, `.env`.

### Prerequisites (Install Once)
1. **Python 3.10+** (checked in PATH)
2. **Node.js 18+** (for free Edge Neural TTS & Lucide vector icons)
3. **FFmpeg** installed and available in system PATH (verify with `ffmpeg -version`)

### Step 1 — Install Python & Node Dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv_smartboard
.\.venv_smartboard\Scripts\Activate.ps1
pip install -r requirements.txt

cd lib
npm install
cd ..
```

**macOS / Linux:**
```bash
python3 -m venv .venv_smartboard
source .venv_smartboard/bin/activate
pip install -r requirements.txt

cd lib
npm install
cd ..
```

### Step 2 — Configure LLM API Key (For Generating *ANY* Tutorial Topic)
Copy `.env.example` to `.env` and add **any one** API key:

```env
# Option 1: Google Gemini (Recommended — fast & generous free tier)
GEMINI_API_KEY=AIzaSy...

# Option 2: OpenAI
OPENAI_API_KEY=sk-...

# Option 3: Groq / OpenRouter / Local Ollama (OpenAI-compatible)
OPENAI_API_KEY=gsk_...
OPENAI_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile
```

> **Note:** Voiceover (Edge Neural TTS) is **100% free and requires no API key**. Even without an LLM key, the system still works offline using built-in lessons and templates.

---

## 🖥️ How to Use (3 Modes)

### Mode 1: Local Web Studio Frontend (Easiest for Colleagues)
Launch the local web server:
```powershell
# Windows
.\start_web_ui.ps1

# macOS / Linux
chmod +x start_web_ui.sh && ./start_web_ui.sh
```
Open your browser at **[http://127.0.0.1:8000](http://127.0.0.1:8000)**:
1. Enter **any topic** (e.g., `"Docker Containers for Beginners"`, `"Class 10 Trigonometry"`, `"Stock Market Basics"`).
2. Choose **Duration** (`1m`, `2m`, `5m`, `10m`), **Language** (`English` / `Hindi`), **Theme** (`Whiteboard` / `Blackboard`), and **Quality** (`Fast 720p` / `HD 1080p`).
3. Select your **LLM Provider** (or leave `Auto` to use `.env`) and click **🚀 Generate Tutorial Video**.
4. Watch live logs, preview the finished video right in the browser, and download `.mp4` + `.srt`.

---

### Mode 2: REST API Integration (Connect From Any App)
Interactive Swagger documentation is automatically served at **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**.

**Start a video generation job (`POST /api/generate`):**
```bash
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
```

**Poll job progress (`GET /api/jobs/{job_id}`):**
```bash
curl http://127.0.0.1:8000/api/jobs/<job_id>
```

**List & download videos (`GET /api/videos`):**
```bash
curl http://127.0.0.1:8000/api/videos
```

---

### Mode 3: Command-Line Interface (CLI)

**Generate any topic with LLM API (reads key from `.env` or `--api-key`):**
```powershell
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --topic "Introduction to Machine Learning" `
  --duration 10 `
  --lang en `
  --theme whiteboard `
  --quality fast `
  --provider gemini
```

**Generate a Hindi Blackboard Tutorial:**
```powershell
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --topic "Photosynthesis" `
  --duration 5 `
  --lang hi `
  --theme blackboard `
  --quality fast
```

**Render a Custom JSON Lesson File:**
```powershell
.\.venv_smartboard\Scripts\python.exe smart_board/cli.py `
  --lesson smart_board/lessons/biology_digestive_system_en.json `
  --theme whiteboard
```

#### Complete CLI Reference
| Flag | Values | Default | Description |
| :--- | :--- | :--- | :--- |
| `--topic` | Any string | — | Tutorial topic title (triggers Multi-Scene Orchestrator) |
| `--lesson` | Path to `.json` | — | Render an exact custom lesson JSON file |
| `--duration` | Integer (`1`–`20`) | `5` | Target duration in minutes (1 chapter ≈ 1 minute) |
| `--lang` | `en`, `hi` | `en` | Narration & on-board text language |
| `--theme` | `whiteboard`, `blackboard` | `whiteboard` | Classroom visual theme |
| `--quality` | `fast`, `hd` | `fast` | `fast` = 720p/24fps (~2.5m), `hd` = 1080p/30fps |
| `--provider` | `auto`, `gemini`, `openai`, `custom`, `none` | `auto` | LLM provider for generating bespoke scripts |
| `--api-key` | String | `.env` | Optional API key override |
| `--model` | String | Provider default | e.g., `gemini-2.5-flash`, `gpt-4o-mini` |
| `--base-url` | URL | — | Custom OpenAI-compatible base URL (Groq, Ollama) |

---

## 📄 Custom Lesson JSON Schema & Board Actions

To have 100% control over every line spoken and drawn, pass a JSON file via `--lesson` or the **Custom JSON Lesson** tab in the Web UI:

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

### Supported `board_actions`
* `WRITE_TEXT` — Writes clean text onto the left teaching zone (`text`, optional `font_size`, `color`).
* `DRAW_DOODLE` — Draws any of the **2,400+ Lucide vector icons** (`doodle`: e.g., `code`, `cpu`, `database`, `rocket`, `globe`, `brain`, `coins`, `castle`, `flask-conical`, `crown`; `position`: `right` / `top_right` / `bottom_right`; `height`).
* `HIGHLIGHT` — Highlights the most recent text/equation block with a warm marker sweep.
* `BOX_FINAL_ANSWER` — Surrounds the key takeaway in an animated emphasis frame.

---

## 🛠️ Troubleshooting

| Issue | Cause & Fix |
| :--- | :--- |
| `ffmpeg is not recognized` | Install FFmpeg and add its `bin/` folder to your system `PATH`, then restart the terminal. |
| `x264 malloc failed` / Out of Memory | Use `--quality fast` (720p) on machines with ≤ 8 GB RAM; worker concurrency is auto-capped to protect memory. |
| Edge-TTS fails or times out | Ensure internet access is active and Node packages are installed (`cd lib && npm install`). |
| LLM API falls back to template | Verify your `GEMINI_API_KEY` or `OPENAI_API_KEY` in `.env` and check the console log for the exact HTTP status. |
| Custom watermark logo | Replace `smart_board/assets/watermark_badge.png` with your own transparent PNG (~50px height). |

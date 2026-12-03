# EduVid — Automated Educational Software Video Generator

A reusable, data-driven command-line & interactive production engine. Every time you run it, provide a **software/tech idea** (plus optional **steps** and optional **transcript**) and it automatically generates a broadcast-grade **60 FPS** video, custom high-contrast thumbnail, burned-in word-synced captions, `.srt`/`.vtt` subtitles, `-14 LUFS` mastered audio with SFX & sidechain-ducked ambient music, and an E-E-A-T `metadata.json` package.

---

## Quick Start — Generate Any Video

### 1. Interactive Wizard (Easiest)
Run the launcher with no arguments and answer the prompts (Idea, Format, optional Steps, optional Transcript, Voice):
```powershell
.\eduvid.ps1
```

### 2. One-Command CLI (Idea + Optional Steps + Optional Transcript)
```powershell
# Idea only (auto-plans steps, script, Manim scenes, Remotion UI, audio & metadata)
.\eduvid.ps1 --idea "Database B-Tree Indexing Explained" --format short

# Idea + custom Steps (pipe-separated OR a .txt/.md file)
.\eduvid.ps1 `
  --idea "How WebSockets Work" `
  --steps "HTTP polling bottleneck | HTTP 101 Upgrade handshake | Full-duplex TCP frames | Live wscat test" `
  --format short

# Idea + custom Steps + your own Transcript (inline string OR path to .txt/.md file)
.\eduvid.ps1 `
  --idea "How Docker Containers Actually Work" `
  --steps my_steps.txt `
  --transcript my_transcript.txt `
  --format short

# Long-Form 16:9 (1920x1080 @ 60 FPS)
.\eduvid.ps1 --idea "Distributed Consensus with Raft" --transcript raft_script.md --format long
```

### 3. Brief File Mode (JSON or YAML)
```powershell
.\eduvid.ps1 --brief examples/docker_brief.json
```

### 4. Review/Edit Storyboard Before Rendering (`--plan-only`)
```powershell
.\eduvid.ps1 --idea "How Git Internals Work" --plan-only
# Edit episodes/how_git_internals_work/script.json as desired, then render:
.\eduvid.ps1 --render-episode how_git_internals_work
```

---

## Optional Cloud Upgrades (`.env`)
Copy `.env.example` to `.env`:
* **LLM Storyboard Director:** Set `GEMINI_API_KEY` or `OPENAI_API_KEY` to auto-author bespoke scripts, CLI commands, and Manim/Remotion scene specs from a single sentence idea (without a key, the built-in offline heuristic compiler handles everything 100% locally!).
* **Cloud Studio Voices:** Set `TTS_PROVIDER=elevenlabs` (`ELEVENLABS_API_KEY`) or `TTS_PROVIDER=openai` (`OPENAI_API_KEY`) — defaults to local **Kokoro-82M ONNX** (`am_michael`, `am_adam`, `af_heart`, `bf_emma`).

---

## Architecture

| Stage | Module | Capabilities |
| :--- | :--- | :--- |
| **1. Storyboard Planner** | `engine/planner/storyboard_builder.py` | Compiles `--idea`, optional `--steps`, optional `--transcript` into atomic beats with Manim + Remotion `visual_data` and custom thumbnail spec |
| **2. Audio & Mastering** | `engine/audio/` | Kokoro-82M / ElevenLabs / OpenAI TTS-HD → per-beat `faster-whisper` word alignment → procedural SFX & sidechain-ducked ambient bed → two-pass `-14 LUFS` EBU R128 master |
| **3. Universal Manim (60 FPS)** | `engine/manim_scenes/universal_scenes.py` | 5 JSON-driven vector templates (`manim_flow`, `manim_shield`, `manim_layers`, `manim_tree`, `manim_transform`) in 1:1 & 16:9 |
| **4. Universal Remotion (60 FPS)** | `remotion/src/components/universal/` | 8 JSON-driven UI templates (`title_hook`, `live_feed`, `code_diff`, `split_contrast`, `inspector`, `terminal`, `steps_roadmap`, `cta_card`) + dynamic `EpisodeThumbnail` + `EpisodeShort` (9:16) & `EpisodeLong` (16:9) |
| **5. QA & SEO** | `engine/qa/`, `engine/metadata/` | Verifies `yuv420p` BT.709, 60 FPS, `-14 LUFS`, duration bounds, extracts midpoint QA frames, exports `metadata.json` + `.srt`/`.vtt` |

# Autonomous Tech Shorts Production Studio

Broadcast-grade, fault-tolerant 60 FPS educational short-form video production studio (`1080x1920`, `62–88s`, `-14.0 LUFS`, `±80ms` forced word-level sync) spanning 20 profit-prioritized engineering episodes across 5 series and 4 batches.

## Workspace Architecture

- `production_state.json` — Fault-tolerant atomic checkpoint state machine across all 20 episodes (Steps 1–7).
- `config/brand_tokens.json` — Single source of truth for canvas (`1080x1920 @ 60 FPS`), platform safe zones, dark engineering color system, typography, and motion physics.
- `config/audio_profile.json` — Broadcast mastering targets (`-14.0 LUFS`, `-1.0 dBTP`, `LRA 7`, `-30 LUFS` sidechain music bed, `48kHz/24-bit` SFX).
- `config/episode_manifest.json` — Complete 20-episode execution order (Batches 1–4), topics, hooks, engines, and lead magnets.
- `shared_assets/` — Bundled `JetBrains Mono`, `Space Grotesk`, `Inter` TTF fonts, 14 synthesized 48kHz/24-bit studio SFX WAVs, and 3 loopable dark ambient synth beds.
- `engines/manim_lib/` — Reusable 9:16 60 FPS Manim CE dark-engineering library (`StudioScene`, `TechNode`, `DataPacket`, `EdgeBeam`, `MetricCounter`, `MemoryBlockGrid`, `BTreeVisualizer`, `TokenBucketNode`, `GlassCalloutCard`, `TimelineSync`).
- `engines/remotion_studio/` — Remotion 4 React/Tailwind v4 studio for syntax-highlighted code diffs, live terminals, Browser DevTools inspectors, kinetic safe-zone captions, glass CTA cards, and dual-format thumbnails.
- `engines/pipeline_scripts/` — Python orchestrators:
  - `state_manager.py` — Atomic state transitions & status manifest
  - `sfx_synthesizer.py` — 48kHz/24-bit Foley/UI SFX + ambient synth bed generator
  - `tts_and_align.py` — ElevenLabs / OpenAI HD TTS + two-pass `-14 LUFS` voice mastering + WhisperX forced alignment
  - `render_remotion.py` — Transparent 60 FPS caption overlay + dual-format thumbnail renderer
  - `compositor.py` — FFmpeg layer compositor + synced SFX + sidechain music bed + broadcast H.264/AAC master
  - `qa_verifier.py` — Automated QA gate (specs, LUFS, true peak, silence gaps, static-frame OpenCV check, asset check)
  - `git_sync.py` — SHA-256 verification, Git commit/push, GitHub Release upload, and safe local render cache purge
  - `verify_env.py` — Full Phase 0 dependency & credential audit

## Credentials Setup

Copy `.env.example` to `.env` (gitignored) or export in your shell environment:

- `ELEVENLABS_API_KEY` *(or `OPENAI_API_KEY`)* — Primary human-grade neural voiceover API
- `GITHUB_REPO_URL` — Remote repository URL for source sync, Git LFS, and batch releases

## CLI Utilities

```powershell
# Check 20-episode production status table
.\.venv\Scripts\python.exe engines\pipeline_scripts\state_manager.py status

# Run Phase 0 environment & credentials verification audit
.\.venv\Scripts\python.exe engines\pipeline_scripts\verify_env.py
```

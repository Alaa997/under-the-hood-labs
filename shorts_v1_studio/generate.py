r"""EduVid Generator — Universal CLI & Interactive Wizard for Educational Software Videos.

Usage examples:
  1. Interactive wizard (prompts for idea, format, optional steps & transcript):
       .\eduvid.ps1
       .\.venv\Scripts\python.exe generate.py

  2. One-command generation from an idea (with optional steps & transcript):
       .\eduvid.ps1 --idea "How Docker Containers Actually Work" --format short
       .\eduvid.ps1 --idea "Database B-Tree Indexes" --steps "Seq scan vs Index | B-Tree pages | EXPLAIN ANALYZE" --transcript my_script.txt

  3. Generate script/storyboard only to inspect/edit before rendering:
       .\eduvid.ps1 --idea "How Git Commits Work" --plan-only
       .\eduvid.ps1 --render-episode how_git_commits_work

  4. Load everything from a JSON/YAML brief file:
       .\eduvid.ps1 --brief examples/docker_brief.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from engine.planner.storyboard_builder import build_storyboard, slugify
from engine.run_pipeline import stage_audio, stage_manim, stage_qa_and_metadata, stage_remotion

PROJECT_ROOT = Path(__file__).resolve().parent
console = Console()


def _interactive_wizard() -> dict:
    console.print(
        Panel.fit(
            "[bold cyan]AUTOMATED EDUCATIONAL SOFTWARE VIDEO ENGINE[/bold cyan]\n"
            "[dim]Provide an idea + optional steps & transcript -> Broadcast 60 FPS Video + Thumbnail + SEO[/dim]",
            border_style="cyan",
        )
    )
    idea = Prompt.ask("[bold white]1. Video Idea / Software Topic[/bold white]").strip()
    if not idea:
        raise SystemExit("An idea/topic is required.")

    fmt = Prompt.ask(
        "[bold white]2. Target Format[/bold white]",
        choices=["short", "long"],
        default="short",
    )

    console.print("[dim]Optional: Enter steps separated by '|' OR a path to a .txt/.md file (press Enter to auto-generate).[/dim]")
    steps = Prompt.ask("[bold white]3. Steps / Outline (optional)[/bold white]", default="").strip()

    console.print("[dim]Optional: Paste transcript text OR a path to a .txt/.md file (press Enter to auto-write).[/dim]")
    transcript = Prompt.ask("[bold white]4. Custom Transcript (optional)[/bold white]", default="").strip()

    series = Prompt.ask(
        "[bold white]5. Playlist / Series Name[/bold white]",
        default="Software Architecture: Novice to Architect",
    ).strip()

    voice = Prompt.ask(
        "[bold white]6. Kokoro Voice[/bold white] (am_michael, am_adam, af_heart, bf_emma)",
        default=os.getenv("KOKORO_VOICE", "am_michael"),
    ).strip()

    plan_only = Confirm.ask(
        "[bold white]7. Stop after generating script.json so you can review/edit before rendering?[/bold white]",
        default=False,
    )

    return {
        "idea": idea,
        "format": fmt,
        "steps": steps or None,
        "transcript": transcript or None,
        "series": series,
        "voice": voice,
        "plan_only": plan_only,
    }


def _load_brief(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yml", ".yaml"):
        import yaml

        return yaml.safe_load(text) or {}
    return json.loads(text)


def run_generator(cfg: dict) -> Path:
    idea: str = cfg["idea"]
    fmt: str = cfg.get("format", "short")
    steps = cfg.get("steps")
    transcript = cfg.get("transcript")
    series: str = cfg.get("series") or "Software Architecture: Novice to Architect"
    ep_slug: str = cfg.get("slug") or slugify(idea)

    if cfg.get("voice"):
        os.environ["KOKORO_VOICE"] = str(cfg["voice"])
    if cfg.get("speed"):
        os.environ["KOKORO_SPEED"] = str(cfg["speed"])
    if cfg.get("provider"):
        os.environ["TTS_PROVIDER"] = str(cfg["provider"])

    ep_dir = PROJECT_ROOT / "episodes" / ep_slug
    ep_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"\n[bold cyan][1/5] Planning Storyboard[/bold cyan] -> [white]{ep_slug}[/white] ({fmt})")
    storyboard = build_storyboard(
        idea=idea,
        steps_raw=steps,
        transcript_raw=transcript,
        fmt=fmt,
        series=series,
        episode_slug=ep_slug,
        loop_ending=bool(cfg.get("loop_ending", True)),
        custom_thumbnail=cfg.get("thumbnail"),
        custom_tags=cfg.get("tags"),
        custom_hashtags=cfg.get("hashtags"),
        custom_citations=cfg.get("citations"),
    )
    script_path = ep_dir / "script.json"
    script_path.write_text(json.dumps(storyboard, indent=2), encoding="utf-8")

    # Show crisp beat preview table
    tbl = Table(title=f"Storyboard Plan ({len(storyboard['beats'])} beats)", show_lines=False)
    tbl.add_column("#", style="cyan", width=3)
    tbl.add_column("Chapter", style="white")
    tbl.add_column("Visual Template", style="magenta")
    tbl.add_column("Words", justify="right", style="green")
    for idx, b in enumerate(storyboard["beats"], start=1):
        tbl.add_row(str(idx), b["chapter"], b.get("visual_template", b["visual_scene"]), str(len(b["caption_text"].split())))
    console.print(tbl)

    if cfg.get("plan_only"):
        console.print(
            Panel.fit(
                f"[bold green]Plan saved![/bold green]\nEdit [cyan]{script_path}[/cyan] then render with:\n"
                f"[white].\\eduvid.ps1 --render-episode {ep_slug}[/white]",
                border_style="green",
            )
        )
        return ep_dir

    return execute_render(ep_dir)


def execute_render(ep_dir: Path) -> Path:
    console.print("\n[bold cyan][2/5] Audio Synthesis, Whisper Word Alignment & -14 LUFS Master[/bold cyan]")
    tl = stage_audio(ep_dir)

    # Auto-calibrate TTS speed for Short-Form if slightly outside the 61-89s monetization window
    if str(tl.get("format", "")).startswith("short"):
        dur = float(tl.get("total_duration_sec", 70.0))
        cur_speed = float(os.getenv("KOKORO_SPEED", "1.20"))
        if dur > 89.0:
            new_speed = min(1.36, round(cur_speed * (dur / 82.0), 2))
            if new_speed > cur_speed + 0.01:
                console.print(f"[yellow]Duration {dur:.1f}s > 89s -> adjusting voice speed {cur_speed} -> {new_speed}[/yellow]")
                os.environ["KOKORO_SPEED"] = str(new_speed)
                tl = stage_audio(ep_dir)
        elif dur < 61.5:
            new_speed = max(0.98, round(cur_speed * (dur / 65.0), 2))
            if new_speed < cur_speed - 0.01:
                console.print(f"[yellow]Duration {dur:.1f}s < 61.5s -> adjusting voice speed {cur_speed} -> {new_speed}[/yellow]")
                os.environ["KOKORO_SPEED"] = str(new_speed)
                tl = stage_audio(ep_dir)

    console.print("\n[bold cyan][3/5] Rendering Data-Driven 60 FPS Manim Vector Scenes[/bold cyan]")
    stage_manim(ep_dir)

    console.print("\n[bold cyan][4/5] Compositing 60 FPS Remotion Master, Captions & Thumbnail[/bold cyan]")
    final_video, thumb_path = stage_remotion(ep_dir)

    console.print("\n[bold cyan][5/5] Running Broadcast QA & Generating SEO Metadata[/bold cyan]")
    qa = stage_qa_and_metadata(ep_dir)

    m = qa["metrics"]
    pack_dir = Path(qa.get("post_pack_dir") or (PROJECT_ROOT / "output"))
    console.print(
        Panel.fit(
            f"[bold green]PRODUCTION COMPLETE ({'ALL QA PASSED' if qa['passed_all'] else 'REVIEW QA WARNINGS'})[/bold green]\n"
            f"Ready Folder:  [cyan]{pack_dir}[/cyan]\n"
            f"Video:         [cyan]{pack_dir / 'video.mp4'}[/cyan]\n"
            f"Post Guide:    [cyan]{pack_dir / 'POST_ME.html'}[/cyan]\n"
            f"Specs:         {m['width']}x{m['height']} @ {m['fps']} FPS | {m['duration_sec']}s | {m['file_size_mb']} MB",
            border_style="green" if qa["passed_all"] else "yellow",
        )
    )
    return pack_dir / "video.mp4"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automated Educational Software Video Generator — supply an idea (+ optional steps & transcript) to render broadcast 60 FPS videos."
    )
    parser.add_argument("--idea", "--topic", dest="idea", help="Software/tech topic or video idea")
    parser.add_argument("--steps", help="Optional outline steps (pipe-separated string OR path to .txt/.md file)")
    parser.add_argument("--transcript", help="Optional custom narration transcript (string OR path to .txt/.md file)")
    parser.add_argument("--format", choices=["short", "long"], default="short", help="short (9:16 61-90s) or long (16:9 1080p)")
    parser.add_argument("--series", default="Software Architecture: Novice to Architect", help="Playlist / series title")
    parser.add_argument("--slug", help="Optional custom folder name under episodes/")
    parser.add_argument("--voice", help="Kokoro voice (e.g. am_michael, am_adam, af_heart, bf_emma)")
    parser.add_argument("--speed", type=float, help="TTS speaking speed multiplier (default: 1.20)")
    parser.add_argument("--provider", choices=["kokoro", "elevenlabs", "openai"], help="Override TTS provider")
    parser.add_argument("--brief", help="Load idea, steps, transcript, and options from a .json or .yaml file")
    parser.add_argument("--plan-only", action="store_true", help="Only generate script.json without rendering")
    parser.add_argument("--render-episode", help="Render an existing episodes/<slug>/script.json directly")

    args = parser.parse_args()

    if args.render_episode:
        ep_dir = PROJECT_ROOT / "episodes" / args.render_episode
        if not (ep_dir / "script.json").exists():
            raise SystemExit(f"Missing script.json in {ep_dir}")
        execute_render(ep_dir)
        return

    if args.brief:
        cfg = _load_brief(Path(args.brief))
        if args.plan_only:
            cfg["plan_only"] = True
        run_generator(cfg)
        return

    if args.idea:
        run_generator(
            {
                "idea": args.idea,
                "steps": args.steps,
                "transcript": args.transcript,
                "format": args.format,
                "series": args.series,
                "slug": args.slug,
                "voice": args.voice,
                "speed": args.speed,
                "provider": args.provider,
                "plan_only": args.plan_only,
            }
        )
        return

    # No CLI arguments -> launch Interactive Wizard
    cfg = _interactive_wizard()
    run_generator(cfg)


if __name__ == "__main__":
    main()

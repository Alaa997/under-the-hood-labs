"""End-to-End Automated Educational Software Video Production Pipeline."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def stage_audio(ep_dir: Path) -> dict:
    from engine.audio.aligner import align_episode
    from engine.audio.sound_design import master_episode_audio
    from engine.audio.tts_engine import synthesize_episode

    script_path = ep_dir / "script.json"
    synthesize_episode(script_path, PROJECT_ROOT)
    manifest_path = ep_dir / "audio" / "beat_timings.json"
    timeline = align_episode(manifest_path)
    timeline_path = ep_dir / "timeline.json"
    master_report = master_episode_audio(timeline_path, PROJECT_ROOT)

    timeline["master_audio_wav"] = master_report["master_wav"]
    timeline["master_audio_aac"] = master_report["master_aac"]
    timeline["loudness_lufs"] = round(master_report["final_loudness"]["input_i"], 2)
    timeline_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    return timeline


def stage_manim(ep_dir: Path) -> list[Path]:
    from engine.manim_scenes.render_episode_scenes import render_all_scenes

    return render_all_scenes(ep_dir, PROJECT_ROOT)


def sync_assets_to_remotion(ep_dir: Path) -> Path:
    """Copy mastered audio, Manim clips, and timeline.json into remotion/public/episode/."""
    remotion_public = PROJECT_ROOT / "remotion" / "public" / "episode"
    if remotion_public.exists():
        shutil.rmtree(remotion_public)
    remotion_public.mkdir(parents=True, exist_ok=True)

    timeline_src = ep_dir / "timeline.json"
    data_dir = PROJECT_ROOT / "remotion" / "src" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(timeline_src, data_dir / "timeline.json")
    shutil.copy2(timeline_src, remotion_public / "timeline.json")
    shutil.copy2(ep_dir / "audio" / "master_audio.wav", remotion_public / "master_audio.wav")

    manim_out = remotion_public / "manim"
    manim_out.mkdir(parents=True, exist_ok=True)
    manim_src_dir = ep_dir / "manim"
    if manim_src_dir.exists():
        for mp4 in manim_src_dir.glob("*.mp4"):
            shutil.copy2(mp4, manim_out / mp4.name)

    print(f"[SYNC] Synced timeline, master audio, and Manim clips to {remotion_public}")
    return remotion_public


def stage_remotion(ep_dir: Path) -> tuple[Path, Path]:
    sync_assets_to_remotion(ep_dir)
    timeline = json.loads((ep_dir / "timeline.json").read_text(encoding="utf-8"))
    is_long = str(timeline.get("format", "short_9x16")).startswith("long")
    comp_id = "EpisodeLong" if is_long else "EpisodeShort"

    remotion_dir = PROJECT_ROOT / "remotion"
    renders_dir = ep_dir / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)

    ep_id = ep_dir.name
    raw_video = renders_dir / "remotion_raw.mp4"
    final_video = renders_dir / f"{ep_id}_final.mp4"
    thumb_path = renders_dir / f"{ep_id}_thumbnail.png"

    npx = "npx.cmd" if sys.platform == "win32" else "npx"

    print(f"[REMOTION] Rendering {comp_id} ({timeline['resolution'][0]}x{timeline['resolution'][1]} @ 60 FPS)...")
    render_cmd = [
        npx,
        "remotion",
        "render",
        "src/index.ts",
        comp_id,
        str(raw_video),
        "--codec=h264",
        "--crf=16",
        "--pixel-format=yuv420p",
        "--audio-codec=aac",
        "--audio-bitrate=320k",
        "--concurrency=3",
        "--overwrite",
    ]
    for attempt in range(1, 4):
        try:
            subprocess.run(render_cmd, cwd=str(remotion_dir), check=True)
            break
        except subprocess.CalledProcessError:
            if attempt == 3:
                raise
            print(f"[REMOTION] Transient browser error on attempt {attempt}/3 — retrying in 4s...")
            import time
            time.sleep(4)

    master_wav = ep_dir / "audio" / "master_audio.wav"
    print("[FFMPEG] Final broadcast encode (H.264 High yuv420p BT.709 + 320kbps AAC + faststart)...")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(raw_video),
            "-i",
            str(master_wav),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-vf",
            "scale=in_range=full:out_range=tv,format=yuv420p",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-crf",
            "16",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-color_range",
            "tv",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            "-shortest",
            str(final_video),
        ],
        check=True,
    )

    print("[REMOTION] Rendering custom high-contrast thumbnail...")
    subprocess.run(
        [
            npx,
            "remotion",
            "still",
            "src/index.ts",
            "EpisodeThumbnail",
            str(thumb_path),
            "--frame=0",
            "--image-format=png",
            "--overwrite",
        ],
        cwd=str(remotion_dir),
        check=True,
    )

    return final_video, thumb_path


def export_to_simple_output(ep_dir: Path) -> Path:
    """Export ONLY post-ready files + 1-click POST_ME.html into output/<NN_Short_Name>/."""
    from engine.metadata.post_pack import export_post_pack

    return export_post_pack(ep_dir, PROJECT_ROOT)


def stage_qa_and_metadata(ep_dir: Path) -> dict:
    from engine.metadata.seo_generator import build_metadata
    from engine.qa.verify_render import verify_deliverable

    ep_id = ep_dir.name
    final_video = ep_dir / "renders" / f"{ep_id}_final.mp4"
    thumb_path = ep_dir / "renders" / f"{ep_id}_thumbnail.png"
    timeline_path = ep_dir / "timeline.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    res = timeline.get("resolution", [1080, 1920])
    is_long = str(timeline.get("format", "short_9x16")).startswith("long")
    dur_min, dur_max = (30.0, 7200.0) if is_long else (61.0, 90.0)

    qa = verify_deliverable(
        final_video,
        timeline_path,
        expected_width=int(res[0]),
        expected_height=int(res[1]),
        expected_fps=float(timeline.get("target_fps", 60.0)),
        min_duration_sec=dur_min,
        max_duration_sec=dur_max,
    )
    print(json.dumps(qa["metrics"], indent=2))
    print(f"[QA] Passed all checks: {qa['passed_all']} -> {qa['checks']}")
    build_metadata(timeline_path, final_video, thumb_path)
    pack_dir = export_to_simple_output(ep_dir)
    qa["post_pack_dir"] = str(pack_dir)
    return qa


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated Educational Software Video Engine")
    parser.add_argument("--episode", required=True, help="Episode folder name under episodes/")
    parser.add_argument(
        "--stage",
        choices=["audio", "manim", "remotion", "qa", "all"],
        default="all",
        help="Pipeline stage to execute",
    )
    args = parser.parse_args()
    ep_dir = PROJECT_ROOT / "episodes" / args.episode
    if not ep_dir.exists():
        raise SystemExit(f"Episode directory not found: {ep_dir}")

    if args.stage in ("audio", "all"):
        stage_audio(ep_dir)
    if args.stage in ("manim", "all"):
        stage_manim(ep_dir)
    if args.stage in ("remotion", "all"):
        stage_remotion(ep_dir)
    if args.stage in ("qa", "all"):
        stage_qa_and_metadata(ep_dir)


if __name__ == "__main__":
    main()

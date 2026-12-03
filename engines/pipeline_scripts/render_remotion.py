"""Remotion render bridge for 60 FPS alpha kinetic captions, CTA cards, and dual-format thumbnails."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from state_manager import REPO_ROOT, get_episode_dir

REMOTION_DIR = REPO_ROOT / "engines" / "remotion_studio"
FPS = 60


def _run_remotion(args: list[str]) -> None:
    cmd = ["npx.cmd", "remotion", *args]
    subprocess.run(cmd, cwd=str(REMOTION_DIR), check=True)


def render_captions_overlay(episode_id: str) -> Path:
    """Render 60 FPS transparent ProRes 4444 kinetic captions strictly inside safe-zone."""
    ep_dir = get_episode_dir(episode_id)
    ts_path = ep_dir / "timestamps.json"
    ts_data = json.loads(ts_path.read_text(encoding="utf-8"))
    duration_sec = float(ts_data["duration_sec"])
    total_frames = max(1, int(round(duration_sec * FPS)))
    out_mov = ep_dir / "renders" / "captions_overlay.mov"

    props = {
        "words": ts_data.get("words", []),
        "maxWordsPerChunk": 3,
        "transparent": True,
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(props, tf, ensure_ascii=False)
        props_path = Path(tf.name)

    try:
        _run_remotion([
            "render",
            "src/index.ts",
            "KineticCaptionOverlay",
            str(out_mov),
            f"--props={props_path}",
            f"--frames=0-{total_frames - 1}",
            "--codec=prores",
            "--prores-profile=4444",
            "--pixel-format=yuva444p10le",
            "--image-format=png",
            "--overwrite",
        ])
    finally:
        props_path.unlink(missing_ok=True)
    return out_mov


def render_thumbnails(episode_id: str, props: dict[str, Any]) -> tuple[Path, Path]:
    """Render both 1080x1920 (thumbnail.png) and 1280x720 (thumbnail_16x9.png) high-CTR covers."""
    ep_dir = get_episode_dir(episode_id)
    vert_path = ep_dir / "thumbnail.png"
    land_path = ep_dir / "thumbnail_16x9.png"

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
        json.dump(props, tf, ensure_ascii=False)
        props_path = Path(tf.name)

    try:
        _run_remotion([
            "still",
            "src/index.ts",
            "ThumbnailVertical",
            str(vert_path),
            f"--props={props_path}",
            "--frame=0",
        ])
        _run_remotion([
            "still",
            "src/index.ts",
            "ThumbnailLandscape",
            str(land_path),
            f"--props={props_path}",
            "--frame=0",
        ])
    finally:
        props_path.unlink(missing_ok=True)
    return vert_path, land_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Remotion render bridge")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cap = sub.add_parser("captions", help="Render 60 FPS transparent kinetic captions MOV")
    p_cap.add_argument("episode_id")

    p_th = sub.add_parser("thumbnails", help="Render 1080x1920 + 1280x720 thumbnails from metadata.json")
    p_th.add_argument("episode_id")

    args = parser.parse_args()
    if args.cmd == "captions":
        out = render_captions_overlay(args.episode_id)
        print(f"Rendered captions overlay: {out}")
    elif args.cmd == "thumbnails":
        ep_dir = get_episode_dir(args.episode_id)
        meta = json.loads((ep_dir / "metadata.json").read_text(encoding="utf-8"))
        v_path, l_path = render_thumbnails(args.episode_id, meta["thumbnail_props"])
        print(f"Rendered thumbnails: {v_path} | {l_path}")


if __name__ == "__main__":
    main()

"""Renders all Manim scenes required by an episode timeline (both universal JSON-driven & legacy bespoke)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

LEGACY_SCENE_CLASS_MAP = {
    "manim_http_plaintext": "ManimHttpPlaintext",
    "manim_tls_tunnel": "ManimTlsTunnel",
    "manim_dns_leak": "ManimDnsLeak",
    "manim_sni_leak": "ManimSniLeak",
    "manim_doh_fix": "ManimDohFix",
    "manim_ech_fix": "ManimEchFix",
}

UNIVERSAL_TEMPLATE_CLASS_MAP = {
    "manim_flow": "UniversalFlowScene",
    "manim_shield": "UniversalShieldScene",
    "manim_layers": "UniversalLayersScene",
    "manim_tree": "UniversalTreeScene",
    "manim_transform": "UniversalTransformScene",
}


def render_all_scenes(ep_dir: Path, project_root: Path) -> list[Path]:
    timeline_path = ep_dir / "timeline.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    manim_out_dir = ep_dir / "manim"
    manim_out_dir.mkdir(parents=True, exist_ok=True)
    media_cache = manim_out_dir / "cache"
    cfg_cache_dir = manim_out_dir / "cache" / "configs"
    cfg_cache_dir.mkdir(parents=True, exist_ok=True)

    legacy_script = project_root / "engine" / "manim_scenes" / "http_https_scenes.py"
    universal_script = project_root / "engine" / "manim_scenes" / "universal_scenes.py"

    is_long = str(timeline.get("format", "short_9x16")).startswith("long")
    res_arg = "1920,1080" if is_long else "1080,1080"
    aspect_env = "16:9" if is_long else "1:1"

    rendered_files: list[Path] = []
    for beat in timeline["beats"]:
        v_scene = beat.get("visual_scene", "")
        v_template = beat.get("visual_template", "")

        if v_template in UNIVERSAL_TEMPLATE_CLASS_MAP:
            cls_name = UNIVERSAL_TEMPLATE_CLASS_MAP[v_template]
            script_to_run = universal_script
            out_name = v_scene or f"{beat['id']}_{v_template}"
            cfg_file = cfg_cache_dir / f"{out_name}.json"
            cfg_file.write_text(json.dumps(beat.get("visual_data", {}), indent=2), encoding="utf-8")
        elif v_scene in LEGACY_SCENE_CLASS_MAP:
            cls_name = LEGACY_SCENE_CLASS_MAP[v_scene]
            script_to_run = legacy_script
            out_name = v_scene
            cfg_file = None
        else:
            continue

        dur_sec = float(beat["duration_sec"]) + 0.25
        print(f"[MANIM] Rendering {out_name} via {cls_name} ({dur_sec:.2f}s @ {res_arg} 60fps)...")

        env = os.environ.copy()
        env["SCENE_DURATION"] = f"{dur_sec:.3f}"
        env["SCENE_ASPECT"] = aspect_env
        if cfg_file is not None:
            env["SCENE_CONFIG_PATH"] = str(cfg_file)

        # Render each scene into an isolated subdir so multiple beats sharing a template never collide
        scene_media_dir = media_cache / out_name
        cmd = [
            sys.executable,
            "-m",
            "manim",
            "render",
            "--format=mp4",
            "--fps=60",
            f"--resolution={res_arg}",
            f"--media_dir={scene_media_dir}",
            "--disable_caching",
            str(script_to_run),
            cls_name,
        ]
        subprocess.run(cmd, env=env, check=True)

        candidates = list(scene_media_dir.rglob(f"{cls_name}.mp4"))
        if not candidates:
            raise FileNotFoundError(f"Manim output not found for {out_name} under {scene_media_dir}")
        src_mp4 = max(candidates, key=lambda p: p.stat().st_mtime)
        dest_mp4 = manim_out_dir / f"{out_name}.mp4"
        shutil.copy2(src_mp4, dest_mp4)
        rendered_files.append(dest_mp4)
        print(f"[MANIM] Saved {dest_mp4.name} ({dest_mp4.stat().st_size / 1e6:.2f} MB)")

    return rendered_files

"""Step 7 Automated Broadcast QA Gate: verifies video specs, LUFS, silence, motion, safe-zone, and assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from state_manager import REPO_ROOT, get_episode_dir

BRAND = json.loads((REPO_ROOT / "config" / "brand_tokens.json").read_text(encoding="utf-8"))
AUDIO_PROFILE = json.loads((REPO_ROOT / "config" / "audio_profile.json").read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_ffprobe(mp4_path: Path) -> dict[str, Any]:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(res.stdout)
    v_stream = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a_stream = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    if not v_stream or not a_stream:
        raise RuntimeError("Missing video or audio stream in final_9x16.mp4")

    num, den = map(float, v_stream["r_frame_rate"].split("/"))
    fps = num / den if den else 0.0
    duration = float(data["format"]["duration"])
    return {
        "width": int(v_stream["width"]),
        "height": int(v_stream["height"]),
        "fps": round(fps, 3),
        "codec_name": v_stream["codec_name"],
        "pix_fmt": v_stream["pix_fmt"],
        "audio_codec": a_stream["codec_name"],
        "audio_sample_rate": int(a_stream["sample_rate"]),
        "duration_sec": round(duration, 3),
    }


def check_loudness(media_path: Path) -> dict[str, float]:
    res = subprocess.run(
        ["ffmpeg", "-i", str(media_path), "-af", "loudnorm=I=-14:TP=-1:LRA=7:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.DOTALL)
    if not matches:
        raise RuntimeError("Failed to measure loudness via FFmpeg loudnorm.")
    stats = json.loads(matches[-1])
    return {
        "integrated_lufs": float(stats["input_i"]),
        "true_peak_dbtp": float(stats["input_tp"]),
        "lra": float(stats["input_lra"]),
    }


def check_dialogue_silence(voice_wav: Path, max_gap_sec: float = 1.2) -> list[dict[str, float]]:
    if not voice_wav.exists():
        return []
    res = subprocess.run(
        ["ffmpeg", "-i", str(voice_wav), "-af", f"silencedetect=noise=-42dB:d={max_gap_sec}", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    gaps: list[dict[str, float]] = []
    for m in re.finditer(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", res.stderr):
        end = float(m.group(1))
        dur = float(m.group(2))
        gaps.append({"start": round(end - dur, 3), "end": round(end, 3), "duration": round(dur, 3)})
    return gaps


def check_static_segments(mp4_path: Path, max_static_sec: float = 3.0, sample_fps: float = 4.0) -> list[dict[str, float]]:
    """Verify zero completely static visual segments > 3.0s using OpenCV frame-difference scanning."""
    cap = cv2.VideoCapture(str(mp4_path))
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV cannot open {mp4_path}")
    vid_fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    step = max(1, int(round(vid_fps / sample_fps)))

    prev_gray = None
    static_start: float | None = None
    violations: list[dict[str, float]] = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % step == 0:
            t_sec = frame_idx / vid_fps
            small = cv2.resize(frame, (270, 480))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            if prev_gray is not None:
                mad = float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32))))
                if mad < 0.15:
                    if static_start is None:
                        static_start = t_sec
                else:
                    if static_start is not None and (t_sec - static_start) > max_static_sec:
                        violations.append({
                            "start": round(static_start, 2),
                            "end": round(t_sec, 2),
                            "duration": round(t_sec - static_start, 2),
                        })
                    static_start = None
            prev_gray = gray
        frame_idx += 1

    total_sec = frame_idx / vid_fps
    if static_start is not None and (total_sec - static_start) > max_static_sec:
        violations.append({
            "start": round(static_start, 2),
            "end": round(total_sec, 2),
            "duration": round(total_sec - static_start, 2),
        })
    cap.release()
    return violations


def run_qa(episode_id: str) -> dict[str, Any]:
    ep_dir = get_episode_dir(episode_id)
    mp4_path = ep_dir / "final_9x16.mp4"
    voice_wav = ep_dir / "audio" / "voice_master.wav"
    failures: list[str] = []

    if not mp4_path.exists() or mp4_path.stat().st_size == 0:
        return {"passed": False, "failures": [f"Missing or empty {mp4_path}"]}

    probe = check_ffprobe(mp4_path)
    loudness = check_loudness(mp4_path)
    silence_gaps = check_dialogue_silence(voice_wav, AUDIO_PROFILE["voice_mastering"]["qa_bounds"]["max_silent_gap_sec"])
    static_segs = check_static_segments(mp4_path, BRAND["motion"]["max_static_duration_sec"])
    checksum = sha256_file(mp4_path)

    # Assert broadcast video rules
    if probe["width"] != 1080 or probe["height"] != 1920:
        failures.append(f"Resolution {probe['width']}x{probe['height']} != 1080x1920")
    if abs(probe["fps"] - 60.0) > 0.1:
        failures.append(f"Frame rate {probe['fps']} != 60.0 fps")
    if probe["codec_name"] != "h264":
        failures.append(f"Video codec {probe['codec_name']} != h264")
    if probe["pix_fmt"] != "yuv420p":
        failures.append(f"Pixel format {probe['pix_fmt']} != yuv420p")
    if not (BRAND["compliance"]["duration_min_sec"] <= probe["duration_sec"] <= BRAND["compliance"]["duration_max_sec"]):
        failures.append(f"Duration {probe['duration_sec']}s outside [62.0, 88.0]s")

    # Assert loudness rules
    qb = AUDIO_PROFILE["voice_mastering"]["qa_bounds"]
    if not (qb["lufs_min"] <= loudness["integrated_lufs"] <= qb["lufs_max"]):
        failures.append(f"Integrated loudness {loudness['integrated_lufs']} LUFS outside [{qb['lufs_min']}, {qb['lufs_max']}]")
    if loudness["true_peak_dbtp"] > qb["true_peak_max_dbtp"]:
        failures.append(f"True peak {loudness['true_peak_dbtp']} dBTP > {qb['true_peak_max_dbtp']} dBTP")

    # Assert pacing & motion rules
    if silence_gaps:
        failures.append(f"Dialogue silent gaps > 1.2s detected: {silence_gaps}")
    if static_segs:
        failures.append(f"Static visual segments > 3.0s detected: {static_segs}")

    # Assert growth assets & lead magnet
    for req_file in ("metadata.json", "thumbnail.png", "beat_sheet.json", "script.json", "timestamps.json"):
        p = ep_dir / req_file
        if not p.exists() or p.stat().st_size == 0:
            failures.append(f"Missing or empty required deliverable: {req_file}")

    lm_dir = ep_dir / "lead_magnet"
    lm_files = [p for p in lm_dir.rglob("*") if p.is_file() and p.name != ".gitkeep"] if lm_dir.exists() else []
    if not lm_files:
        failures.append("Lead magnet folder is empty (/lead_magnet/ must contain companion deliverable).")

    report = {
        "episode_id": episode_id,
        "passed": len(failures) == 0,
        "checksum_sha256": checksum,
        "probe": probe,
        "loudness": loudness,
        "silence_gaps": silence_gaps,
        "static_segments": static_segs,
        "lead_magnet_files": [str(p.relative_to(ep_dir)) for p in lm_files],
        "failures": failures,
    }
    (ep_dir / "qa_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 7: Automated Broadcast QA Gate")
    parser.add_argument("episode_id")
    args = parser.parse_args()
    report = run_qa(args.episode_id)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()

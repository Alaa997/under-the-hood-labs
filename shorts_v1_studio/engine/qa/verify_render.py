"""Broadcast-grade QA Verification for rendered MP4 deliverables."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any


def probe_video(video_path: Path) -> dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def measure_audio_lufs(video_path: Path) -> dict[str, float]:
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vn",
        "-af",
        "loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    m = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", proc.stderr)
    if not m:
        raise RuntimeError(f"Could not measure LUFS on {video_path}")
    raw = json.loads(m.group(0))
    return {k: float(v) for k, v in raw.items() if k != "normalization_type"}


def extract_qa_frames(video_path: Path, timeline_path: Path, out_dir: Path) -> list[Path]:
    """Extract midpoint frames for representative narrative beats for visual QA inspection."""
    out_dir.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    beats = timeline["beats"]
    # Select 8 representative beats spanning every visual scene type
    pick_indices = sorted(
        set(
            [
                0,
                2,
                3,
                4,
                6,
                8,
                12,
                13,
                14,
                len(beats) - 1,
            ]
        )
    )
    saved: list[Path] = []
    for idx in pick_indices:
        if idx >= len(beats):
            continue
        b = beats[idx]
        t_mid = (float(b["start_sec"]) + float(b["speech_end_sec"])) / 2.0
        frame_path = out_dir / f"qa_{idx:02d}_{b['id']}.png"
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-ss",
                    f"{t_mid:.3f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-update",
                    "1",
                    str(frame_path),
                ],
                check=True,
            )
            saved.append(frame_path)
        except subprocess.CalledProcessError:
            print(f"[QA] Warning: skipped preview frame {frame_path.name} at {t_mid:.2f}s")
    return saved


def verify_deliverable(
    video_path: Path,
    timeline_path: Path,
    expected_width: int = 1080,
    expected_height: int = 1920,
    expected_fps: float = 60.0,
    min_duration_sec: float = 61.0,
    max_duration_sec: float = 90.0,
) -> dict[str, Any]:
    """Verify video/audio technical specifications and extract visual QA frames."""
    probe = probe_video(video_path)
    v_stream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    a_stream = next(s for s in probe["streams"] if s["codec_type"] == "audio")

    num, den = map(float, v_stream["r_frame_rate"].split("/"))
    fps = num / den
    width = int(v_stream["width"])
    height = int(v_stream["height"])
    pix_fmt = v_stream["pix_fmt"]
    v_codec = v_stream["codec_name"]
    duration = float(probe["format"]["duration"])
    v_bitrate_mbps = int(v_stream.get("bit_rate", probe["format"].get("bit_rate", 0))) / 1e6
    a_codec = a_stream["codec_name"]
    a_sr = int(a_stream["sample_rate"])
    a_bitrate_kbps = int(a_stream.get("bit_rate", 0)) / 1000.0

    loudness = measure_audio_lufs(video_path)
    lufs = loudness["input_i"]
    tp = loudness["input_tp"]

    checks = {
        "resolution_ok": (width == expected_width and height == expected_height),
        "fps_ok": abs(fps - expected_fps) < 0.05,
        "pix_fmt_ok": pix_fmt == "yuv420p",
        "video_codec_ok": v_codec in ("h264", "hevc"),
        "audio_codec_ok": a_codec == "aac" and a_sr == 48000,
        "audio_bitrate_ok": a_bitrate_kbps >= 280.0,
        "duration_monetizable_ok": (min_duration_sec <= duration <= max_duration_sec),
        "loudness_target_ok": (-14.8 <= lufs <= -13.2) and (tp <= -0.5),
    }

    qa_frames_dir = timeline_path.parent / "qa_frames"
    frames = extract_qa_frames(video_path, timeline_path, qa_frames_dir)

    report = {
        "video_path": str(video_path),
        "passed_all": all(checks.values()),
        "checks": checks,
        "metrics": {
            "width": width,
            "height": height,
            "fps": round(fps, 3),
            "pix_fmt": pix_fmt,
            "video_codec": v_codec,
            "video_bitrate_mbps": round(v_bitrate_mbps, 2),
            "audio_codec": a_codec,
            "audio_sample_rate": a_sr,
            "audio_bitrate_kbps": round(a_bitrate_kbps, 1),
            "duration_sec": round(duration, 3),
            "integrated_lufs": round(lufs, 2),
            "true_peak_dbtp": round(tp, 2),
            "loudness_range_lu": round(loudness.get("input_lra", 0.0), 2),
            "file_size_mb": round(video_path.stat().st_size / (1024 * 1024), 2),
        },
        "qa_frames": [str(f) for f in frames],
    }

    report_path = timeline_path.parent / "qa_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report

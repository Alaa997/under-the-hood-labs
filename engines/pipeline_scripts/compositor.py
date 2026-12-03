"""Step 5 Orchestrator: FFmpeg video compositing, SFX timing, sidechained music bed, and -14 LUFS master."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from state_manager import REPO_ROOT, get_episode_dir, mark_step_completed

BRAND = json.loads((REPO_ROOT / "config" / "brand_tokens.json").read_text(encoding="utf-8"))
AUDIO_PROFILE = json.loads((REPO_ROOT / "config" / "audio_profile.json").read_text(encoding="utf-8"))
SFX_DIR = REPO_ROOT / "shared_assets" / "sfx"
MUSIC_DIR = REPO_ROOT / "shared_assets" / "music"


def resolve_sfx_events(script_data: dict[str, Any], timestamps_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Map script SFX cues to millisecond-accurate word timestamps."""
    words = timestamps_data.get("words", [])
    events: list[dict[str, Any]] = []
    for cue in script_data.get("sfx_cues", []):
        name = cue["sfx"]
        wav = SFX_DIR / f"{name}.wav"
        if not wav.exists():
            continue
        t_sec = cue.get("time_sec")
        if t_sec is None and cue.get("anchor_word"):
            needle = str(cue["anchor_word"]).lower().strip()
            occ = int(cue.get("occurrence", 1))
            seen = 0
            for w in words:
                tok = str(w["word"]).lower().strip(".,!?;:'\"()[]{}")
                if needle == tok or needle in tok:
                    seen += 1
                    if seen == occ:
                        t_sec = float(w["start"]) + float(cue.get("offset_sec", 0.0))
                        break
        if t_sec is not None:
            events.append({
                "sfx": name,
                "path": wav,
                "time_ms": max(0, int(round(float(t_sec) * 1000.0))),
                "gain_db": float(cue.get("gain_db", AUDIO_PROFILE["sfx"]["default_gain_db"])),
            })
    return events


def mix_audio_master(
    voice_master: Path,
    music_bed: Path,
    sfx_events: list[dict[str, Any]],
    duration_sec: float,
    final_mix_wav: Path,
) -> dict[str, float]:
    """Mix mastered voice + sidechain-ducked -30 LUFS ambient bed + synced SFX, then two-pass -14 LUFS master."""
    sc = AUDIO_PROFILE["music_bed"]["sidechain"]
    ln = AUDIO_PROFILE["voice_mastering"]["loudnorm"]

    inputs: list[str] = [
        "-i", str(voice_master),
        "-stream_loop", "-1", "-i", str(music_bed),
    ]
    filter_parts: list[str] = [
        "[0:a]asplit=2[v_main][v_sc]",
        (
            f"[1:a]atrim=0:{duration_sec:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I={AUDIO_PROFILE['music_bed']['target_lufs']}:TP=-3.0:LRA=9,"
            f"afade=t=in:st=0:d={AUDIO_PROFILE['music_bed']['fade_in_sec']},"
            f"afade=t=out:st={max(0.0, duration_sec - AUDIO_PROFILE['music_bed']['fade_out_sec']):.3f}:d={AUDIO_PROFILE['music_bed']['fade_out_sec']}"
            f"[bed_norm]"
        ),
        (
            f"[bed_norm][v_sc]sidechaincompress="
            f"threshold={sc['threshold']}:ratio={sc['ratio']}:attack={sc['attack_ms']}:release={sc['release_ms']}:knee={sc['knee']}"
            f"[bed_ducked]"
        ),
    ]

    mix_labels = ["[v_main]", "[bed_ducked]"]
    for idx, ev in enumerate(sfx_events):
        in_idx = idx + 2
        inputs.extend(["-i", str(ev["path"])])
        lbl = f"[sfx_{idx}]"
        delay = ev["time_ms"]
        gain = ev["gain_db"]
        filter_parts.append(
            f"[{in_idx}:a]volume={gain}dB,adelay={delay}|{delay},apad=whole_dur={duration_sec:.3f}[sfx_p_{idx}];"
            f"[sfx_p_{idx}]atrim=0:{duration_sec:.3f}[sfx_{idx}]"
        )
        mix_labels.append(lbl)

    n_mix = len(mix_labels)
    filter_parts.append(
        f"{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:normalize=0,alimiter=limit=0.95[premix]"
    )

    tmp_premix = final_mix_wav.with_suffix(".premix.wav")
    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[premix]",
            "-t", f"{duration_sec:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(tmp_premix),
        ],
        check=True,
        capture_output=True,
    )

    # Pinpoint two-pass loudness calibration on full program mix -> -14.0 LUFS / <= -1.0 dBTP
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(tmp_premix),
            "-af", f"loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    stats = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)[-1])
    gain_db = float(ln["target_integrated_lufs"]) - float(stats["input_i"])
    tp_limit = 10.0 ** ((float(ln["target_true_peak_dbtp"]) - 0.5) / 20.0)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(tmp_premix),
            "-af", f"volume={gain_db:.2f}dB,aresample=192000,alimiter=level=false:limit={tp_limit:.4f}:attack=3:release=50,aresample=48000",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(final_mix_wav),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    tmp_premix.unlink(missing_ok=True)

    p_ver = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(final_mix_wav),
            "-af", f"loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    ver_stats = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p_ver.stderr, re.DOTALL)[-1])
    return {
        "integrated_lufs": float(ver_stats["input_i"]),
        "true_peak_dbtp": float(ver_stats["input_tp"]),
        "lra": float(ver_stats["input_lra"]),
    }


def composite_episode(
    episode_id: str,
    base_video: Path,
    overlay_videos: list[Path],
    caption_overlay: Path | None,
    music_track_name: str = "dark_tech_pulse_d_minor.wav",
) -> dict[str, Any]:
    ep_dir = get_episode_dir(episode_id)
    script_data = json.loads((ep_dir / "script.json").read_text(encoding="utf-8"))
    ts_data = json.loads((ep_dir / "timestamps.json").read_text(encoding="utf-8"))

    duration_sec = float(ts_data["duration_sec"])
    voice_master = ep_dir / "audio" / "voice_master.wav"
    final_mix_wav = ep_dir / "audio" / "final_mix.wav"
    final_mp4 = ep_dir / "final_9x16.mp4"
    music_bed = MUSIC_DIR / music_track_name

    sfx_events = resolve_sfx_events(script_data, ts_data)
    mix_stats = mix_audio_master(voice_master, music_bed, sfx_events, duration_sec, final_mix_wav)

    # Assemble video stack: optional seamless backdrop loop + base_video + alpha overlays + captions
    backdrop_loop = REPO_ROOT / "shared_assets" / "backdrop_loop_9x16_60fps.mp4"
    v_inputs: list[str] = []
    vf_parts: list[str] = []
    layer_idx = 0

    if backdrop_loop.exists():
        v_inputs.extend(["-stream_loop", "-1", "-i", str(backdrop_loop)])
        vf_parts.append(
            f"[{layer_idx}:v]scale={BRAND['canvas']['width']}:{BRAND['canvas']['height']}:flags=lanczos,"
            f"fps={BRAND['canvas']['fps']},format=rgba[v_acc_0]"
        )
        cur = "[v_acc_0]"
        layer_idx += 1
        all_layers = [p for p in [base_video, *overlay_videos, caption_overlay] if p is not None and p.exists()]
        for i, lv in enumerate(all_layers, start=1):
            v_inputs.extend(["-i", str(lv)])
            vf_parts.append(
                f"[{layer_idx}:v]scale={BRAND['canvas']['width']}:{BRAND['canvas']['height']}:flags=lanczos,"
                f"fps={BRAND['canvas']['fps']},format=rgba[ov_{i}]"
            )
            nxt = f"[v_acc_{i}]"
            vf_parts.append(f"{cur}[ov_{i}]overlay=0:0:shortest=0:eof_action=pass{nxt}")
            cur = nxt
            layer_idx += 1
    else:
        v_inputs.extend(["-i", str(base_video)])
        vf_parts.append(
            f"[0:v]scale={BRAND['canvas']['width']}:{BRAND['canvas']['height']}:flags=lanczos,"
            f"fps={BRAND['canvas']['fps']},format=rgba[v0]"
        )
        cur = "[v0]"
        layer_idx = 1
        overlays = [p for p in [*overlay_videos, caption_overlay] if p is not None and p.exists()]
        for i, ov in enumerate(overlays, start=1):
            v_inputs.extend(["-i", str(ov)])
            vf_parts.append(
                f"[{layer_idx}:v]scale={BRAND['canvas']['width']}:{BRAND['canvas']['height']}:flags=lanczos,"
                f"fps={BRAND['canvas']['fps']},format=rgba[ov{i}]"
            )
            nxt = f"[v{i}]"
            vf_parts.append(f"{cur}[ov{i}]overlay=0:0:shortest=0:eof_action=pass{nxt}")
            cur = nxt
            layer_idx += 1

    audio_idx = layer_idx
    v_inputs.extend(["-i", str(final_mix_wav)])
    vf_parts.append(f"{cur}format={BRAND['canvas']['pixel_format']}[vout]")
    overlays = [p for p in [*overlay_videos, caption_overlay] if p is not None and p.exists()]

    subprocess.run(
        [
            "ffmpeg", "-y", *v_inputs,
            "-filter_complex", ";".join(vf_parts),
            "-map", "[vout]",
            "-map", f"{audio_idx}:a",
            "-t", f"{duration_sec:.3f}",
            "-r", str(BRAND["canvas"]["fps"]),
            "-c:v", BRAND["canvas"]["video_codec"],
            "-crf", str(BRAND["canvas"]["crf"]),
            "-preset", BRAND["canvas"]["preset"],
            "-pix_fmt", BRAND["canvas"]["pixel_format"],
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", AUDIO_PROFILE["aac_bitrate"], "-ar", "48000",
            "-movflags", "+faststart",
            str(final_mp4),
        ],
        check=True,
        capture_output=True,
    )

    mark_step_completed(
        episode_id,
        "STEP_5_COMPOSITE",
        duration_sec=duration_sec,
        lufs_integrated=mix_stats["integrated_lufs"],
        notes=f"Composited {len(overlays)} overlays + {len(sfx_events)} SFX cues",
    )
    return {"final_mp4": str(final_mp4), "duration_sec": duration_sec, "mix_stats": mix_stats}


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 5: Composite final 1080x1920 60FPS broadcast MP4")
    parser.add_argument("episode_id")
    parser.add_argument("--base-video", required=True)
    parser.add_argument("--overlay", action="append", default=[])
    parser.add_argument("--captions", default=None)
    parser.add_argument("--music", default="dark_tech_pulse_d_minor.wav")
    args = parser.parse_args()

    res = composite_episode(
        args.episode_id,
        base_video=Path(args.base_video),
        overlay_videos=[Path(p) for p in args.overlay],
        caption_overlay=Path(args.captions) if args.captions else None,
        music_track_name=args.music,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

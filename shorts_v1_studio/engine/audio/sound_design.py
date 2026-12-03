"""Procedural Broadcast Sound Design, Sidechain Ducking & -14 LUFS EBU R128 Mastering."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy import signal

SAMPLE_RATE = 48000


def _stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """Convert mono signal to equal-power stereo (-1.0 left .. +1.0 right)."""
    angle = (pan + 1.0) * np.pi / 4.0
    return np.stack([mono * np.cos(angle), mono * np.sin(angle)], axis=1).astype(np.float32)


def generate_sfx_library(sfx_dir: Path) -> dict[str, Path]:
    """Synthesize a crisp, modern tech-documentary SFX library (48 kHz stereo WAV)."""
    sfx_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    files: dict[str, Path] = {}

    def save(name: str, data: np.ndarray) -> None:
        peak = float(np.max(np.abs(data))) + 1e-9
        norm = (data / peak * 0.90).astype(np.float32)
        p = sfx_dir / f"{name}.wav"
        sf.write(str(p), norm, SAMPLE_RATE, subtype="PCM_24")
        files[name] = p

    # 1. impact_hit: Punchy cinematic sub drop + tight transient click
    dur = 0.55
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    freq = 140.0 * np.exp(-t * 11.0) + 42.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    sub = np.sin(phase) * np.exp(-t * 6.5)
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 90.0)
    sos = signal.butter(2, [800.0, 6500.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    click = signal.sosfilt(sos, click) * 0.65
    save("impact_hit", _stereo(np.tanh((sub + click) * 1.4)))

    # 2. whoosh_fast: Stereo bandpass-swept pink-like air whoosh
    for name, dur, f0, f1 in [("whoosh_fast", 0.34, 280.0, 3200.0), ("whoosh_soft", 0.48, 220.0, 1900.0)]:
        n = int(dur * SAMPLE_RATE)
        t = np.linspace(0, dur, n, endpoint=False)
        noise = rng.normal(0, 1, n)
        # Pinkish tilt
        sos_lp = signal.butter(2, 4200.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
        noise = signal.sosfilt(sos_lp, noise)
        env = np.sin(np.pi * t / dur) ** 1.6
        # Sweep filter via short overlapping chunks
        out_l = np.zeros(n, dtype=np.float32)
        out_r = np.zeros(n, dtype=np.float32)
        blocks = 24
        step = n // blocks
        for b in range(blocks):
            i0 = b * step
            i1 = min(n, i0 + step * 2)
            frac = b / max(blocks - 1, 1)
            fc = f0 * (f1 / f0) ** np.sin(frac * np.pi * 0.85)
            lo = max(90.0, fc * 0.55)
            hi = min(12000.0, fc * 1.65)
            sos_bp = signal.butter(2, [lo, hi], btype="bandpass", fs=SAMPLE_RATE, output="sos")
            seg = signal.sosfilt(sos_bp, noise[i0:i1])
            win = np.hanning(len(seg))
            pan = -0.35 + 0.70 * frac
            st = _stereo(seg * win, pan=pan)
            out_l[i0:i1] += st[:, 0]
            out_r[i0:i1] += st[:, 1]
        save(name, np.stack([out_l * env, out_r * env], axis=1))

    # 3. alert_glitch: Crisp security warning double-pulse + digital stutter
    dur = 0.38
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    p1 = ((t >= 0.00) & (t < 0.085)).astype(np.float32)
    p2 = ((t >= 0.115) & (t < 0.22)).astype(np.float32)
    carrier = (
        0.55 * np.sin(2 * np.pi * 620 * t)
        + 0.35 * np.sin(2 * np.pi * 930 * t)
        + 0.18 * signal.square(2 * np.pi * 310 * t)
    )
    glitch = rng.normal(0, 0.25, len(t)) * ((t >= 0.085) & (t < 0.115))
    sig = carrier * (p1 + p2) * np.exp(-t * 4.0) + glitch
    sos_bp = signal.butter(2, [280.0, 5200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    sig = signal.sosfilt(sos_bp, sig)
    save("alert_glitch", _stereo(sig, pan=0.08))

    # 4. lock_click: Mechanical latch transient + crystalline confirmation chime
    dur = 0.36
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    latch1 = rng.normal(0, 1, len(t)) * np.exp(-t * 180.0)
    latch2 = rng.normal(0, 1, len(t)) * np.exp(-np.maximum(0, t - 0.055) * 140.0) * (t >= 0.055)
    sos_m = signal.butter(2, [1200.0, 7200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    latch = signal.sosfilt(sos_m, latch1 * 0.7 + latch2)
    chime = (
        0.45 * np.sin(2 * np.pi * 1046.5 * np.maximum(0, t - 0.05))
        + 0.30 * np.sin(2 * np.pi * 1567.98 * np.maximum(0, t - 0.05))
    ) * np.exp(-np.maximum(0, t - 0.05) * 14.0) * (t >= 0.05)
    save("lock_click", _stereo(latch * 0.8 + chime * 0.65))

    # 5. scan_ping: Subtle futuristic telemetry ping
    dur = 0.32
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    ping = (
        0.65 * np.sin(2 * np.pi * 1318.5 * t)
        + 0.35 * np.sin(2 * np.pi * 1975.5 * t)
    ) * np.exp(-t * 16.0) * (1.0 - np.exp(-t * 250.0))
    save("scan_ping", _stereo(ping, pan=-0.12))

    # 6. typing_burst: 6 realistic damped mechanical key taps
    dur = 0.58
    n = int(dur * SAMPLE_RATE)
    out = np.zeros((n, 2), dtype=np.float32)
    tap_times = [0.02, 0.095, 0.16, 0.245, 0.33, 0.42]
    for k, ts in enumerate(tap_times):
        idx = int(ts * SAMPLE_RATE)
        tn = int(0.05 * SAMPLE_RATE)
        tt = np.linspace(0, 0.05, tn, endpoint=False)
        body = np.sin(2 * np.pi * (240 + k * 25) * tt) * np.exp(-tt * 95.0)
        snap = rng.normal(0, 1, tn) * np.exp(-tt * 220.0)
        sos_k = signal.butter(2, [900.0, 6200.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
        tap = body * 0.45 + signal.sosfilt(sos_k, snap) * 0.75
        st = _stereo(tap, pan=-0.2 + 0.08 * k)
        end = min(n, idx + tn)
        out[idx:end] += st[: end - idx]
    save("typing_burst", out)

    # 7. success_chime: Clean ascending major 9th glassy synth chord
    dur = 0.65
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    notes = [(523.25, 0.00), (659.25, 0.055), (783.99, 0.11), (1174.66, 0.165)]
    acc = np.zeros_like(t)
    for freq, delay in notes:
        dt = np.maximum(0.0, t - delay)
        active = (t >= delay).astype(np.float32)
        acc += (np.sin(2 * np.pi * freq * dt) + 0.25 * np.sin(4 * np.pi * freq * dt)) * np.exp(-dt * 6.5) * active
    save("success_chime", _stereo(acc))

    # 8. loop_riser: Smooth shimmering riser for seamless loop return
    dur = 0.75
    t = np.linspace(0, dur, int(dur * SAMPLE_RATE), endpoint=False)
    env = (t / dur) ** 2.4 * np.clip((dur - t) / 0.04, 0.0, 1.0)
    f_sweep = 220.0 * (4.0 ** (t / dur))
    ph = 2.0 * np.pi * np.cumsum(f_sweep) / SAMPLE_RATE
    shimmer = (0.55 * np.sin(ph) + 0.30 * np.sin(ph * 1.5) + 0.15 * rng.normal(0, 1, len(t))) * env
    sos_r = signal.butter(2, [350.0, 4800.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    save("loop_riser", _stereo(signal.sosfilt(sos_r, shimmer)))

    return files


def generate_ambient_bed(duration_sec: float, out_path: Path) -> Path:
    """Synthesize an original dark-tech ambient synth/lo-fi bed (48 kHz stereo)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(duration_sec * SAMPLE_RATE))
    t = np.linspace(0.0, duration_sec, n, endpoint=False, dtype=np.float64)

    # Smooth 4-chord progression (8 seconds per cycle: Cm9 -> Abmaj7 -> Fm9 -> G7sus4)
    chords = [
        [130.81, 155.56, 196.00, 233.08, 293.66],  # Cm9
        [103.83, 155.56, 196.00, 246.94, 311.13],  # Abmaj7
        [87.31, 130.81, 155.56, 196.00, 261.63],   # Fm9
        [98.00, 146.83, 174.61, 196.00, 261.63],   # G7sus4
    ]
    bar_sec = 4.0
    pad_l = np.zeros(n, dtype=np.float64)
    pad_r = np.zeros(n, dtype=np.float64)

    num_bars = int(np.ceil(duration_sec / bar_sec))
    for b in range(num_bars):
        i0 = int(b * bar_sec * SAMPLE_RATE)
        i1 = min(n, int((b + 1) * bar_sec * SAMPLE_RATE))
        if i0 >= i1:
            break
        tb = t[i0:i1] - b * bar_sec
        chord = chords[b % len(chords)]
        # Smooth crossfade envelope per chord
        seg_len = i1 - i0
        env = np.ones(seg_len, dtype=np.float64)
        fade = min(int(0.45 * SAMPLE_RATE), seg_len // 3)
        if fade > 0:
            env[:fade] = np.linspace(0.0, 1.0, fade) ** 1.3
            env[-fade:] = np.linspace(1.0, 0.0, fade) ** 1.3

        acc_l = np.zeros(seg_len, dtype=np.float64)
        acc_r = np.zeros(seg_len, dtype=np.float64)
        for idx, f in enumerate(chord):
            detune = 0.0032 * (1 if idx % 2 == 0 else -1)
            # Subtle warm analog drift
            lfo = 1.0 + 0.0012 * np.sin(2.0 * np.pi * (0.25 + 0.07 * idx) * tb)
            w_l = np.sin(2.0 * np.pi * f * (1.0 - detune) * lfo * tb) + 0.22 * np.sin(4.0 * np.pi * f * tb)
            w_r = np.sin(2.0 * np.pi * f * (1.0 + detune) * lfo * tb) + 0.22 * np.sin(4.0 * np.pi * f * tb)
            weight = 0.30 if idx == 0 else 0.16
            acc_l += w_l * weight
            acc_r += w_r * weight

        pad_l[i0:i1] += acc_l * env
        pad_r[i0:i1] += acc_r * env

    # Subtle pulsing sub-bass at 105 BPM (quarter notes every 0.5714s) for modern momentum
    beat_sec = 60.0 / 105.0
    beat_phase = (t % beat_sec) / beat_sec
    pulse_env = np.exp(-beat_phase * 5.2) * (1.0 - np.exp(-beat_phase * 45.0))
    bass_roots = [65.41, 51.91, 43.65, 49.00]
    bass_freq = np.array([bass_roots[int(ti // bar_sec) % 4] for ti in t])
    bass_ph = 2.0 * np.pi * np.cumsum(bass_freq) / SAMPLE_RATE
    sub_pulse = 0.32 * np.sin(bass_ph) * pulse_env

    # Gentle high-frequency air texture (filtered softly so it never competes with voice sibilance)
    rng = np.random.default_rng(7)
    air = rng.normal(0.0, 0.012, n)
    sos_air = signal.butter(2, [180.0, 1400.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    air = signal.sosfilt(sos_air, air)

    stereo = np.stack([pad_l + sub_pulse + air, pad_r + sub_pulse - air], axis=1)

    # Low-pass carve above 1850 Hz so vocal presence band (2-5 kHz) stays pristine
    sos_carve = signal.butter(3, 1850.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    stereo[:, 0] = signal.sosfilt(sos_carve, stereo[:, 0])
    stereo[:, 1] = signal.sosfilt(sos_carve, stereo[:, 1])

    # Normalize bed to clean headroom before ducking/mixing
    peak = float(np.max(np.abs(stereo))) + 1e-9
    stereo = (stereo / peak * 0.45).astype(np.float32)

    # Gentle intro/outro fades (keeps seamless loop clean)
    f_in = int(0.35 * SAMPLE_RATE)
    f_out = int(0.35 * SAMPLE_RATE)
    stereo[:f_in] *= np.linspace(0.0, 1.0, f_in, dtype=np.float32)[:, None]
    stereo[-f_out:] *= np.linspace(1.0, 0.0, f_out, dtype=np.float32)[:, None]

    sf.write(str(out_path), stereo, SAMPLE_RATE, subtype="PCM_24")
    return out_path


def _measure_ffmpeg_loudness(audio_path: Path) -> dict[str, float]:
    """Run FFmpeg EBU R128 loudnorm analysis pass and parse measured metrics."""
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(audio_path),
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", proc.stderr)
    if not match:
        raise RuntimeError(f"Failed to parse FFmpeg loudnorm JSON:\n{proc.stderr[-600:]}")
    raw = json.loads(match.group(0))
    return {k: float(v) for k, v in raw.items() if k != "normalization_type"}


def master_episode_audio(timeline_path: Path, project_root: Path) -> dict[str, Any]:
    """Mix dialogue + sidechain-ducked ambient bed + keyframe SFX and master to -14 LUFS."""
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    ep_dir = timeline_path.parent
    audio_dir = ep_dir / "audio"
    sfx_dir = project_root / "assets" / "sfx"

    sfx_files = generate_sfx_library(sfx_dir)
    vo_mono, sr = sf.read(timeline["voiceover_raw_path"], dtype="float32")
    assert sr == SAMPLE_RATE, f"Expected 48 kHz voiceover, got {sr}"
    if vo_mono.ndim > 1:
        vo_mono = np.mean(vo_mono, axis=1)

    n = len(vo_mono)
    duration_sec = n / SAMPLE_RATE

    bed_path = project_root / "assets" / "music" / f"ambient_bed_{timeline['episode_id']}.wav"
    generate_ambient_bed(duration_sec, bed_path)
    bed_stereo, _ = sf.read(str(bed_path), dtype="float32")
    if len(bed_stereo) < n:
        pad = np.zeros((n - len(bed_stereo), 2), dtype=np.float32)
        bed_stereo = np.vstack([bed_stereo, pad])
    else:
        bed_stereo = bed_stereo[:n]

    # --- Automatic Sidechain Ducking driven by speech RMS envelope ---
    # Compute smooth speech activity envelope (40ms RMS window + fast attack / smooth release)
    win_samples = int(0.040 * SAMPLE_RATE)
    sq = vo_mono.astype(np.float64) ** 2
    kernel = np.ones(win_samples, dtype=np.float64) / win_samples
    rms = np.sqrt(np.convolve(sq, kernel, mode="same") + 1e-12)

    # Normalize speech activity into [0, 1] gate
    speech_active = np.clip((rms - 0.012) / 0.065, 0.0, 1.0)
    # Smooth with asymmetric attack/release envelope follower (downsampled by 64 for speed)
    ds = 64
    sub = speech_active[::ds]
    env = np.zeros_like(sub)
    att = 1.0 - np.exp(-1.0 / (0.035 * SAMPLE_RATE / ds))
    rel = 1.0 - np.exp(-1.0 / (0.320 * SAMPLE_RATE / ds))
    cur = 0.0
    for i, val in enumerate(sub):
        coeff = att if val > cur else rel
        cur += coeff * (val - cur)
        env[i] = cur
    env_full = np.interp(np.arange(n), np.arange(len(env)) * ds, env).astype(np.float32)

    # Target bed level: ~ -28 LUFS in pauses, ducked ~ -34 LUFS (-6.5 dB extra) during speech
    # Relative to voiceover (~ -16 dBFS RMS), gain 0.16 in pauses and 0.075 under speech
    duck_gain = 0.175 - 0.100 * env_full
    bed_ducked = bed_stereo * duck_gain[:, None]

    # --- Place Keyframe-Synced SFX ---
    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    sfx_events: list[dict[str, Any]] = []
    for beat in timeline["beats"]:
        sfx_name = beat.get("sfx")
        if not sfx_name or sfx_name not in sfx_files:
            continue
        clip, _ = sf.read(str(sfx_files[sfx_name]), dtype="float32")
        # Trigger slightly ahead (-35ms) for punchy perceptual sync with visual cuts
        t_sec = max(0.0, float(beat["start_sec"]) - 0.035)
        start_idx = int(round(t_sec * SAMPLE_RATE))
        end_idx = min(n, start_idx + len(clip))
        if end_idx > start_idx:
            # Subtle, tastefully balanced SFX gain (-14 to -18 dB under dialogue peak)
            sfx_gain = 0.24 if sfx_name in ("impact_hit", "alert_glitch") else 0.18
            sfx_bus[start_idx:end_idx] += clip[: end_idx - start_idx] * sfx_gain
            sfx_events.append({"beat_id": beat["id"], "sfx": sfx_name, "time_sec": round(t_sec, 3)})

    # --- Premaster Stereo Mix ---
    vo_stereo = np.stack([vo_mono, vo_mono], axis=1)
    premaster = vo_stereo * 0.92 + bed_ducked + sfx_bus
    # Prevent clipping before loudnorm pass
    peak = float(np.max(np.abs(premaster))) + 1e-9
    if peak > 0.95:
        premaster = premaster / peak * 0.92

    premaster_path = audio_dir / "mix_premaster.wav"
    sf.write(str(premaster_path), premaster, SAMPLE_RATE, subtype="PCM_24")

    # --- Two-Pass EBU R128 Broadcast Mastering to -14.0 LUFS ---
    print("[AUDIO] Measuring premaster loudness (Pass 1)...")
    stats = _measure_ffmpeg_loudness(premaster_path)
    print(f"[AUDIO] Premaster: {stats['input_i']:.2f} LUFS | TP: {stats['input_tp']:.2f} dBTP | LRA: {stats['input_lra']:.2f} LU")

    master_wav = audio_dir / "master_audio.wav"
    master_aac = audio_dir / "master_audio.m4a"
    loudnorm_filter = (
        f"loudnorm=I=-14:TP=-1.5:LRA=7:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(premaster_path),
            "-af",
            loudnorm_filter,
            "-ar",
            str(SAMPLE_RATE),
            "-c:a",
            "pcm_s24le",
            str(master_wav),
        ],
        check=True,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(master_wav),
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            str(SAMPLE_RATE),
            str(master_aac),
        ],
        check=True,
    )

    final_stats = _measure_ffmpeg_loudness(master_wav)
    print(
        f"[AUDIO] MASTER VERIFIED -> Integrated: {final_stats['input_i']:.2f} LUFS | "
        f"True Peak: {final_stats['input_tp']:.2f} dBTP | LRA: {final_stats['input_lra']:.2f} LU"
    )

    report = {
        "master_wav": str(master_wav),
        "master_aac": str(master_aac),
        "ambient_bed": str(bed_path),
        "duration_sec": round(duration_sec, 4),
        "sfx_events": sfx_events,
        "premaster_loudness": stats,
        "final_loudness": final_stats,
    }
    (audio_dir / "master_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report

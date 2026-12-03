"""Programmatic 48kHz/24-bit studio Foley/UI SFX & dark ambient synth bed generator."""

from __future__ import annotations

from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf

REPO_ROOT = Path(__file__).resolve().parents[2]
SFX_DIR = REPO_ROOT / "shared_assets" / "sfx"
MUSIC_DIR = REPO_ROOT / "shared_assets" / "music"
SR = 48000


def _normalize_stereo(mono_or_stereo: np.ndarray, peak_db: float = -1.5) -> np.ndarray:
    arr = np.asarray(mono_or_stereo, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=-1)
    peak = np.max(np.abs(arr)) + 1e-12
    target = 10.0 ** (peak_db / 20.0)
    return np.clip(arr * (target / peak), -0.99, 0.99)


def _save_wav(path: Path, audio: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), audio, SR, subtype="PCM_24")


def _t(dur: float) -> np.ndarray:
    return np.linspace(0.0, dur, int(SR * dur), endpoint=False)


def _bp_filter(x: np.ndarray, low: float, high: float, order: int = 4) -> np.ndarray:
    sos = signal.butter(order, [low, high], btype="bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def _lp_filter(x: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    sos = signal.butter(order, cutoff, btype="lowpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def synth_whoosh() -> np.ndarray:
    rng = np.random.default_rng(101)
    t = _t(0.45)
    noise = rng.standard_normal(len(t))
    # Swept bandpass via chunked overlap + low sub body
    env = np.sin(np.pi * t / t[-1]) ** 1.7
    low_band = _bp_filter(noise, 180, 900)
    high_band = _bp_filter(noise, 900, 4200)
    sweep = (1.0 - t / t[-1]) * low_band + (t / t[-1]) * high_band
    sub = 0.25 * np.sin(2 * np.pi * (95 + 140 * (t / t[-1])) * t)
    L = (sweep + sub) * env
    R = (np.roll(sweep, 38) + sub) * env
    return _normalize_stereo(np.stack([L, R], axis=-1), -2.0)


def synth_pop() -> np.ndarray:
    t = _t(0.11)
    freq = 680 * np.exp(-26 * t) + 190
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-32 * t) * (1.0 - np.exp(-600 * t))
    sig = np.sin(phase) * env + 0.25 * np.sin(2 * phase) * np.exp(-55 * t)
    return _normalize_stereo(sig, -2.0)


def synth_click() -> np.ndarray:
    rng = np.random.default_rng(102)
    t = _t(0.055)
    imp = _bp_filter(rng.standard_normal(len(t)), 1800, 7500) * np.exp(-130 * t)
    tone = np.sin(2 * np.pi * 2400 * t) * np.exp(-90 * t) * 0.45
    return _normalize_stereo(imp + tone, -2.5)


def synth_keystroke() -> np.ndarray:
    rng = np.random.default_rng(103)
    t = _t(0.075)
    # Tactile mechanical switch: initial click + bottom-out thock
    click = _bp_filter(rng.standard_normal(len(t)), 2200, 8200) * np.exp(-170 * t)
    delay = int(0.014 * SR)
    thock_env = np.zeros_like(t)
    thock_env[delay:] = np.exp(-85 * (t[delay:] - t[delay]))
    thock = np.sin(2 * np.pi * 260 * t) * thock_env * 0.65
    return _normalize_stereo(click + thock, -2.5)


def synth_error_buzz() -> np.ndarray:
    t = _t(0.38)
    # Dissonant minor-second saw/square buzz filtered for modern UI feel
    f1, f2 = 148.0, 156.8
    s1 = signal.sawtooth(2 * np.pi * f1 * t)
    s2 = signal.sawtooth(2 * np.pi * f2 * t)
    pulse = 0.5 * (1.0 + np.sign(np.sin(2 * np.pi * 12 * t))) * 0.35 + 0.65
    env = np.exp(-4.5 * t) * (1.0 - np.exp(-200 * t))
    sig = _lp_filter((s1 + s2) * 0.5, 1600) * pulse * env
    return _normalize_stereo(sig, -2.0)


def synth_lock_snap() -> np.ndarray:
    rng = np.random.default_rng(104)
    t = _t(0.22)
    # Dual metallic latch click + resonant vault body
    hit1 = _bp_filter(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-110 * t)
    d = int(0.048 * SR)
    t2 = np.maximum(0.0, t - t[d])
    mask = (np.arange(len(t)) >= d).astype(float)
    hit2 = (np.sin(2 * np.pi * 520 * t2) + 0.5 * np.sin(2 * np.pi * 1380 * t2)) * np.exp(-32 * t2) * mask
    sub = np.sin(2 * np.pi * 125 * t2) * np.exp(-25 * t2) * mask * 0.7
    return _normalize_stereo(hit1 * 0.7 + hit2 * 0.8 + sub, -1.5)


def synth_data_ping() -> np.ndarray:
    t = _t(0.28)
    # Glassy cyan harmonic ping (C6 + G6 shimmer)
    env = np.exp(-12.5 * t) * (1.0 - np.exp(-450 * t))
    s1 = np.sin(2 * np.pi * 1046.5 * t)
    s2 = 0.42 * np.sin(2 * np.pi * 1567.98 * t) * np.exp(-18 * t)
    s3 = 0.18 * np.sin(2 * np.pi * 2093.0 * t) * np.exp(-26 * t)
    L = (s1 + s2 + s3) * env
    R = (s1 + s2 * np.cos(0.4) + s3) * env
    return _normalize_stereo(np.stack([L, R], axis=-1), -2.0)


def synth_bass_drop() -> np.ndarray:
    t = _t(0.75)
    # Sub-bass pitch drop 135Hz -> 38Hz with crisp transient punch
    freq = 38.0 + 97.0 * np.exp(-7.5 * t)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-3.2 * t) * (1.0 - np.exp(-350 * t))
    sub = np.tanh(1.6 * np.sin(phase)) * env
    punch = np.sin(2 * np.pi * 220 * t) * np.exp(-45 * t) * 0.35
    return _normalize_stereo(sub + punch, -1.0)


def synth_success_chime() -> np.ndarray:
    t = _t(0.65)
    # Bright major-9th arpeggiated chime (C5 -> E5 -> G5 -> D6)
    notes = [(0.00, 523.25), (0.065, 659.25), (0.13, 783.99), (0.20, 1174.66)]
    out_l = np.zeros_like(t)
    out_r = np.zeros_like(t)
    for idx, (onset, freq) in enumerate(notes):
        dt = np.maximum(0.0, t - onset)
        mask = (t >= onset).astype(float)
        env = np.exp(-7.2 * dt) * (1.0 - np.exp(-350 * dt)) * mask
        tone = (np.sin(2 * np.pi * freq * dt) + 0.3 * np.sin(4 * np.pi * freq * dt) * np.exp(-14 * dt)) * env
        pan = 0.35 + 0.1 * idx
        out_l += tone * (1.0 - pan * 0.5)
        out_r += tone * (0.5 + pan * 0.5)
    return _normalize_stereo(np.stack([out_l, out_r], axis=-1), -1.8)


def synth_glitch_static() -> np.ndarray:
    rng = np.random.default_rng(105)
    t = _t(0.32)
    raw = rng.standard_normal(len(t))
    # Bit-crushed gated bursts
    gate = (np.sin(2 * np.pi * 28 * t) > -0.15).astype(float)
    crushed = np.round(raw * 6.0) / 6.0
    sig = _bp_filter(crushed, 600, 6800) * gate * np.exp(-4.0 * t)
    return _normalize_stereo(sig, -2.5)


def synth_radar_ping() -> np.ndarray:
    t = _t(0.55)
    env = np.exp(-5.8 * t) * (1.0 - np.exp(-260 * t))
    sig = (np.sin(2 * np.pi * 1320 * t) + 0.25 * np.sin(2 * np.pi * 2640 * t) * np.exp(-12 * t)) * env
    return _normalize_stereo(sig, -2.2)


def synth_rewind_zip() -> np.ndarray:
    t = _t(0.36)
    freq = 280.0 * np.exp(4.8 * (t / t[-1]))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.sin(np.pi * t / t[-1]) ** 1.1
    sig = _lp_filter(signal.sawtooth(phase) * 0.5 + np.sin(phase) * 0.5, 5200) * env
    return _normalize_stereo(sig, -2.2)


def synth_shield_clang() -> np.ndarray:
    t = _t(0.42)
    # Inharmonic metallic shield deflection + solid low lock
    ratios = [1.0, 1.47, 2.09, 2.86, 3.74]
    base = 340.0
    sig = np.zeros_like(t)
    for i, r in enumerate(ratios):
        sig += (0.8 ** i) * np.sin(2 * np.pi * base * r * t) * np.exp(-(9 + i * 6) * t)
    thud = np.sin(2 * np.pi * 110 * t) * np.exp(-18 * t) * 0.8
    return _normalize_stereo(sig * 0.5 + thud, -1.5)


def synth_counter_tick() -> np.ndarray:
    t = _t(0.04)
    env = np.exp(-140 * t)
    sig = (np.sin(2 * np.pi * 1850 * t) + 0.5 * np.sin(2 * np.pi * 3700 * t)) * env
    return _normalize_stereo(sig, -3.0)


def synth_ambient_bed(filename: str, root_hz: float, bpm: float, duration_sec: float = 95.0, seed: int = 7) -> None:
    """Synthesize a clean, seamlessly loopable 95-second dark tech ambient synth bed at 48kHz/24-bit."""
    rng = np.random.default_rng(seed)
    t = _t(duration_sec)
    beat_hz = bpm / 60.0

    # Deep warm sub drone (root + fifth)
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * (beat_hz / 16.0) * t)
    drone = (
        0.48 * np.sin(2 * np.pi * root_hz * t)
        + 0.22 * np.sin(2 * np.pi * (root_hz * 1.5) * t + 0.3 * lfo)
        + 0.14 * np.sin(2 * np.pi * (root_hz * 2.0) * t) * (0.6 + 0.4 * lfo)
    )

    # Subtle pulsing 8th-note dark arpeggio pad (minor pentatonic intervals)
    step_sec = 0.5 / beat_hz
    intervals = [1.0, 1.1892, 1.3348, 1.4983, 1.7818, 1.4983, 1.3348, 1.1892]
    arp = np.zeros_like(t)
    n_steps = int(duration_sec / step_sec)
    for i in range(n_steps):
        start = int(i * step_sec * SR)
        end = min(len(t), start + int(step_sec * 1.4 * SR))
        dt = np.arange(end - start) / SR
        freq = root_hz * 4.0 * intervals[i % len(intervals)]
        env = np.exp(-6.5 * dt) * (1.0 - np.exp(-160 * dt))
        arp[start:end] += 0.16 * np.sin(2 * np.pi * freq * dt) * env

    # Soft muted sub pulse on quarter notes
    pulse_phase = (t * beat_hz) % 1.0
    kick_env = np.exp(-16.0 * pulse_phase)
    kick = 0.24 * np.sin(2 * np.pi * (root_hz * (1.0 + 1.4 * np.exp(-28 * pulse_phase))) * t) * kick_env

    # Airy dark texture (heavily low-passed noise)
    air = _bp_filter(rng.standard_normal(len(t)), 240, 1400) * 0.04 * (0.6 + 0.4 * lfo)

    mix_l = _lp_filter(drone + arp + kick + air, 2200)
    mix_r = _lp_filter(drone + np.roll(arp, int(0.012 * SR)) + kick + np.roll(air, int(0.019 * SR)), 2200)

    # Smooth fade in/out for clean loop boundary
    fade = int(0.5 * SR)
    ramp = np.linspace(0.0, 1.0, fade)
    mix_l[:fade] *= ramp
    mix_r[:fade] *= ramp
    mix_l[-fade:] *= ramp[::-1]
    mix_r[-fade:] *= ramp[::-1]

    stereo = _normalize_stereo(np.stack([mix_l, mix_r], axis=-1), peak_db=-6.0)
    _save_wav(MUSIC_DIR / filename, stereo)


def build_all_assets() -> None:
    sfx_map = {
        "whoosh.wav": synth_whoosh,
        "pop.wav": synth_pop,
        "click.wav": synth_click,
        "keystroke.wav": synth_keystroke,
        "error_buzz.wav": synth_error_buzz,
        "lock_snap.wav": synth_lock_snap,
        "data_ping.wav": synth_data_ping,
        "bass_drop.wav": synth_bass_drop,
        "success_chime.wav": synth_success_chime,
        "glitch_static.wav": synth_glitch_static,
        "radar_ping.wav": synth_radar_ping,
        "rewind_zip.wav": synth_rewind_zip,
        "shield_clang.wav": synth_shield_clang,
        "counter_tick.wav": synth_counter_tick,
    }
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)

    for name, fn in sfx_map.items():
        _save_wav(SFX_DIR / name, fn())
        print(f"[SFX] Generated {SFX_DIR / name}")

    beds = [
        ("dark_tech_pulse_d_minor.wav", 55.0, 108.0, 95.0, 11),
        ("cyber_ambient_c_minor.wav", 65.41, 100.0, 95.0, 22),
        ("architect_focus_f_minor.wav", 43.65, 114.0, 95.0, 33),
    ]
    for fname, root_hz, bpm, dur, seed in beds:
        synth_ambient_bed(fname, root_hz, bpm, dur, seed)
        print(f"[MUSIC] Generated {MUSIC_DIR / fname}")


if __name__ == "__main__":
    build_all_assets()

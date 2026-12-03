"""Human-grade Voice Synthesis Engine supporting Kokoro-82M ONNX, ElevenLabs, and OpenAI TTS-HD."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import requests
import soundfile as sf
from dotenv import load_dotenv
from scipy import signal

try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass

load_dotenv()

SAMPLE_RATE = 48000  # Broadcast video standard 48 kHz

KOKORO_MODEL_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"
)
KOKORO_VOICES_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
)


def _resample_to_48k(audio: np.ndarray, orig_sr: int) -> np.ndarray:
    """High-quality polyphase resample to 48 kHz mono float32."""
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)
    audio = audio.astype(np.float32)
    if orig_sr == SAMPLE_RATE:
        return audio
    gcd = np.gcd(SAMPLE_RATE, orig_sr)
    return signal.resample_poly(audio, SAMPLE_RATE // gcd, orig_sr // gcd).astype(np.float32)


def _trim_silence(audio: np.ndarray, sr: int = SAMPLE_RATE, threshold_db: float = -42.0) -> np.ndarray:
    """Trim leading and trailing digital silence while preserving natural breath tails."""
    if len(audio) == 0:
        return audio
    thresh = 10 ** (threshold_db / 20.0)
    above = np.where(np.abs(audio) > thresh)[0]
    if len(above) == 0:
        return audio
    pad_lead = int(0.025 * sr)
    pad_tail = int(0.055 * sr)
    start = max(0, int(above[0]) - pad_lead)
    end = min(len(audio), int(above[-1]) + pad_tail)
    trimmed = audio[start:end].copy()
    # Micro fade-in/out to prevent clicks
    fade = min(int(0.008 * sr), len(trimmed) // 4)
    if fade > 0:
        trimmed[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        trimmed[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return trimmed


def _apply_voice_polish(audio: np.ndarray, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Subtle studio vocal chain: high-pass rumble removal + presence lift + gentle dynamics."""
    # 1. Clean 75 Hz high-pass filter
    sos_hp = signal.butter(2, 75.0, btype="highpass", fs=sr, output="sos")
    out = signal.sosfiltfilt(sos_hp, audio).astype(np.float32)

    # 2. Gentle warm presence boost (~3.2 kHz subtle shelf-like peaking blend)
    sos_pres = signal.butter(2, [2200.0, 5200.0], btype="bandpass", fs=sr, output="sos")
    presence = signal.sosfiltfilt(sos_pres, out).astype(np.float32)
    out = out + 0.14 * presence

    # 3. Soft-knee peak control so transients are punchy and consistent
    peak = float(np.max(np.abs(out))) + 1e-9
    if peak > 0.0:
        out = out / peak * 0.88
    out = np.tanh(out * 1.12) / np.tanh(1.12)
    return out.astype(np.float32)


def _ensure_kokoro_models(models_dir: Path) -> tuple[Path, Path]:
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / "kokoro-v1.0.onnx"
    voices_path = models_dir / "voices-v1.0.bin"

    for path, url in [(model_path, KOKORO_MODEL_URL), (voices_path, KOKORO_VOICES_URL)]:
        if not path.exists() or path.stat().st_size < 1_000_000:
            print(f"[TTS] Downloading {path.name}...")
            tmp = path.with_suffix(path.suffix + ".tmp")
            with requests.get(url, stream=True, timeout=180) as resp:
                resp.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            f.write(chunk)
            tmp.replace(path)
            print(f"[TTS] Saved {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
    return model_path, voices_path


class VoiceSynthesizer:
    """Pluggable broadcast voice synthesizer."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.provider = os.getenv("TTS_PROVIDER", "kokoro").strip().lower()
        self._kokoro = None

        if self.provider == "elevenlabs" and not os.getenv("ELEVENLABS_API_KEY"):
            print("[TTS] ELEVENLABS_API_KEY unset -> falling back to local Kokoro-82M ONNX.")
            self.provider = "kokoro"
        elif self.provider == "openai" and not os.getenv("OPENAI_API_KEY"):
            print("[TTS] OPENAI_API_KEY unset -> falling back to local Kokoro-82M ONNX.")
            self.provider = "kokoro"

    def _init_kokoro(self) -> Any:
        if self._kokoro is None:
            from kokoro_onnx import Kokoro

            model_path, voices_path = _ensure_kokoro_models(self.project_root / "models" / "kokoro")
            self._kokoro = Kokoro(str(model_path), str(voices_path))
        return self._kokoro

    def synthesize_line(self, text: str) -> np.ndarray:
        if self.provider == "elevenlabs":
            return self._synth_elevenlabs(text)
        if self.provider == "openai":
            return self._synth_openai(text)
        return self._synth_kokoro(text)

    def _synth_kokoro(self, text: str) -> np.ndarray:
        kokoro = self._init_kokoro()
        voice = os.getenv("KOKORO_VOICE", "am_michael")
        speed = float(os.getenv("KOKORO_SPEED", "1.20"))
        samples, sr = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
        audio = _resample_to_48k(np.asarray(samples, dtype=np.float32), int(sr))
        return _trim_silence(audio, SAMPLE_RATE)

    def _synth_elevenlabs(self, text: str) -> np.ndarray:
        api_key = os.environ["ELEVENLABS_API_KEY"]
        voice_id = os.getenv("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")
        model_id = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_44100"
        resp = requests.post(
            url,
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            json={
                "text": text,
                "model_id": model_id,
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.78, "style": 0.35},
            },
            timeout=60,
        )
        resp.raise_for_status()
        pcm = np.frombuffer(resp.content, dtype=np.int16).astype(np.float32) / 32768.0
        return _trim_silence(_resample_to_48k(pcm, 44100), SAMPLE_RATE)

    def _synth_openai(self, text: str) -> np.ndarray:
        api_key = os.environ["OPENAI_API_KEY"]
        model = os.getenv("OPENAI_TTS_MODEL", "tts-1-hd")
        voice = os.getenv("OPENAI_TTS_VOICE", "onyx")
        resp = requests.post(
            "https://api.openai.com/v1/audio/speech",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "voice": voice, "input": text, "response_format": "pcm"},
            timeout=60,
        )
        resp.raise_for_status()
        pcm = np.frombuffer(resp.content, dtype=np.int16).astype(np.float32) / 32768.0
        return _trim_silence(_resample_to_48k(pcm, 24000), SAMPLE_RATE)


def synthesize_episode(script_path: Path, project_root: Path) -> dict[str, Any]:
    """Synthesize all beats of an episode script and save per-beat WAVs + combined voiceover."""
    script = json.loads(script_path.read_text(encoding="utf-8"))
    ep_dir = script_path.parent
    audio_dir = ep_dir / "audio"
    beats_dir = audio_dir / "beats"
    beats_dir.mkdir(parents=True, exist_ok=True)

    synth = VoiceSynthesizer(project_root)
    print(f"[TTS] Synthesizing {len(script['beats'])} beats using provider='{synth.provider}'...")

    lead_in_sec = 0.12
    chunks: list[np.ndarray] = [np.zeros(int(lead_in_sec * SAMPLE_RATE), dtype=np.float32)]
    cursor = lead_in_sec
    beat_records: list[dict[str, Any]] = []

    for idx, beat in enumerate(script["beats"]):
        beat_id = beat["id"]
        tts_text = beat["tts_text"]
        pause_after = float(beat.get("pause_after_sec", 0.18))

        raw_audio = synth.synthesize_line(tts_text)
        polished = _apply_voice_polish(raw_audio, SAMPLE_RATE)
        speech_dur = len(polished) / SAMPLE_RATE

        beat_wav = beats_dir / f"{beat_id}.wav"
        sf.write(str(beat_wav), polished, SAMPLE_RATE, subtype="PCM_24")

        start_sec = round(cursor, 4)
        speech_end_sec = round(cursor + speech_dur, 4)
        end_sec = round(cursor + speech_dur + pause_after, 4)

        chunks.append(polished)
        if pause_after > 0:
            chunks.append(np.zeros(int(round(pause_after * SAMPLE_RATE)), dtype=np.float32))

        beat_records.append(
            {
                **beat,
                "index": idx,
                "wav_path": str(beat_wav),
                "start_sec": start_sec,
                "speech_end_sec": speech_end_sec,
                "end_sec": end_sec,
                "speech_duration_sec": round(speech_dur, 4),
                "duration_sec": round(end_sec - start_sec, 4),
            }
        )
        print(f"  [{idx + 1:02d}/{len(script['beats'])}] {beat_id}: {start_sec:6.2f}s -> {end_sec:6.2f}s ({speech_dur:.2f}s speech)")
        cursor = end_sec

    full_vo = np.concatenate(chunks)
    vo_path = audio_dir / "voiceover_raw.wav"
    sf.write(str(vo_path), full_vo, SAMPLE_RATE, subtype="PCM_24")

    total_sec = round(len(full_vo) / SAMPLE_RATE, 4)
    print(f"[TTS] Complete voiceover saved to {vo_path.name} | Total duration: {total_sec:.2f}s")

    manifest = {
        "episode_id": script["episode_id"],
        "idea": script.get("idea", script["title"]),
        "title": script["title"],
        "series": script["series"],
        "playlist_level": script["playlist_level"],
        "format": script["format"],
        "target_fps": script["target_fps"],
        "resolution": script["resolution"],
        "target_duration_range_sec": script.get("target_duration_range_sec", [61, 90]),
        "technical_citations": script.get("technical_citations", []),
        "thumbnail": script.get("thumbnail"),
        "custom_tags": script.get("custom_tags", []),
        "custom_hashtags": script.get("custom_hashtags", []),
        "tts_provider": synth.provider,
        "sample_rate": SAMPLE_RATE,
        "total_duration_sec": total_sec,
        "voiceover_raw_path": str(vo_path),
        "beats": beat_records,
    }
    manifest_path = audio_dir / "beat_timings.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

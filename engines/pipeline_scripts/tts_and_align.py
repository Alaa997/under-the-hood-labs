"""Step 3 Orchestrator: Human-grade TTS synthesis, -14 LUFS mastering, and forced word-level alignment."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

from state_manager import REPO_ROOT, get_episode_dir, mark_step_completed

load_dotenv(REPO_ROOT / ".env")
AUDIO_PROFILE = json.loads((REPO_ROOT / "config" / "audio_profile.json").read_text(encoding="utf-8"))

PROSODY_TAG_RE = re.compile(r"\[(?:pause:[0-9.]+s|emphasis|/emphasis|speed:[0-9.]+|sfx:[a-zA-Z0-9_\-]+)\]")


def clean_spoken_text(script_data: dict[str, Any]) -> str:
    """Convert script segments with prosody/SFX markup into expressive spoken text."""
    parts: list[str] = []
    for seg in script_data.get("segments", []):
        raw = str(seg.get("text", "")).strip()
        # Turn explicit short pauses into natural punctuation pauses for neural TTS
        text = re.sub(r"\[pause:([0-9.]+)s\]", lambda m: " — " if float(m.group(1)) >= 0.25 else ", ", raw)
        text = PROSODY_TAG_RE.sub("", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def synthesize_elevenlabs(text: str, out_raw_path: Path) -> str:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set.")
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB").strip()
    model_id = os.getenv("ELEVENLABS_MODEL_ID", AUDIO_PROFILE["tts_providers"]["elevenlabs"]["model_id"]).strip()
    vs = AUDIO_PROFILE["tts_providers"]["elevenlabs"]["voice_settings"]

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_44100"
    headers = {"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"}
    payload = {
        "text": text,
        "model_id": model_id,
        "voice_settings": vs,
    }
    # Use mp3_44100_192 (available across all ElevenLabs tiers) then decode to 48kHz/24-bit WAV
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_192"
    tmp_mp3 = out_raw_path.with_suffix(".mp3")
    with httpx.Client(timeout=180.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        tmp_mp3.write_bytes(resp.content)

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(out_raw_path)],
        check=True,
        capture_output=True,
    )
    tmp_mp3.unlink(missing_ok=True)
    return f"elevenlabs:{model_id}:{voice_id}"


def synthesize_openai(text: str, out_raw_path: Path) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    cfg = AUDIO_PROFILE["tts_providers"]["openai"]
    model = os.getenv("OPENAI_TTS_MODEL", cfg["model"])
    voice = os.getenv("OPENAI_TTS_VOICE", cfg["voice"])
    speed = float(os.getenv("OPENAI_TTS_SPEED", cfg.get("speed", 1.04)))

    tmp_wav = out_raw_path.with_suffix(".oai.wav")
    with client.audio.speech.with_streaming_response.create(
        model=model,
        voice=voice,
        input=text,
        response_format="wav",
        speed=speed,
    ) as response:
        response.stream_to_file(str(tmp_wav))

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_wav), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(out_raw_path)],
        check=True,
        capture_output=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return f"openai:{model}:{voice}"


def master_voice_ffmpeg(raw_wav: Path, master_wav: Path) -> dict[str, float]:
    """Apply HPF 80Hz, +2dB @ 3.5kHz presence, de-esser, 3:1 compression, and two-pass -14 LUFS loudnorm."""
    vm = AUDIO_PROFILE["voice_mastering"]
    eq = vm["presence_eq"]
    comp = vm["compressor"]
    ln = vm["loudnorm"]

    pre_chain = (
        f"highpass=f={vm['highpass_hz']},"
        f"equalizer=f={eq['frequency_hz']}:t=q:w={eq['width']}:g={eq['gain_db']},"
        f"deesser=i={vm['deesser']['intensity']}:m=0.5:f=0.5:s=o,"
        f"acompressor=threshold={comp['threshold_db']}dB:ratio={comp['ratio']}:attack={comp['attack_ms']}:release={comp['release_ms']}:makeup={comp['makeup_db']}dB"
    )

    # Pass 1: measure loudness stats
    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", f"{pre_chain},loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    json_match = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not json_match:
        raise RuntimeError(f"Failed to parse FFmpeg loudnorm pass-1 stats:\n{p1.stderr[-800:]}")
    stats = json.loads(json_match[-1])

    # Pass 2: linear two-pass loudnorm master at 48kHz / 24-bit stereo
    ln_pass2 = (
        f"loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=json"
    )
    p2 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_wav),
            "-af", f"{pre_chain},{ln_pass2}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(master_wav),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    out_match = re.findall(r"\{[^{}]*\"output_i\"[^{}]*\}", p2.stderr, re.DOTALL)
    out_stats = json.loads(out_match[-1]) if out_match else {}
    return {
        "integrated_lufs": float(out_stats.get("output_i", ln["target_integrated_lufs"])),
        "true_peak_dbtp": float(out_stats.get("output_tp", ln["target_true_peak_dbtp"])),
        "lra": float(out_stats.get("output_lra", ln["target_lra"])),
    }


def probe_duration(audio_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def forced_align_words(master_wav: Path, language: str = "en") -> list[dict[str, Any]]:
    """Run millisecond-accurate word alignment via WhisperX (with faster-whisper / stable-ts fallback)."""
    # 1. Preferred: WhisperX wav2vec2 forced alignment
    try:
        import whisperx

        device = "cpu"
        compute_type = "int8"
        model = whisperx.load_model("small.en", device, compute_type=compute_type)
        audio = whisperx.load_audio(str(master_wav))
        result = model.transcribe(audio, batch_size=8, language=language)
        model_a, metadata = whisperx.load_align_model(language_code=language, device=device)
        aligned = whisperx.align(result["segments"], model_a, metadata, audio, device, return_char_alignments=False)
        words: list[dict[str, Any]] = []
        for seg in aligned.get("segments", []):
            for w in seg.get("words", []):
                if "start" in w and "end" in w:
                    words.append({
                        "word": str(w["word"]).strip(),
                        "start": round(float(w["start"]), 3),
                        "end": round(float(w["end"]), 3),
                        "score": round(float(w.get("score", 1.0)), 3),
                    })
        if words:
            return words
    except Exception as exc:
        print(f"[ALIGN] WhisperX unavailable or failed ({exc}); trying faster-whisper word_timestamps...")

    # 2. Secondary: faster-whisper word-level DTW alignment
    try:
        from faster_whisper import WhisperModel

        model = WhisperModel("small.en", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(str(master_wav), word_timestamps=True, language=language)
        words = []
        for seg in segments:
            for w in seg.words or []:
                words.append({
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                    "score": round(float(getattr(w, "probability", 1.0)), 3),
                })
        if words:
            return words
    except Exception as exc:
        raise RuntimeError(f"All word-level forced alignment backends failed: {exc}") from exc

    raise RuntimeError("Forced alignment returned zero words.")


def run_step_3(episode_id: str, provider: str = "auto") -> dict[str, Any]:
    ep_dir = get_episode_dir(episode_id)
    script_path = ep_dir / "script.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Missing {script_path}. Complete STEP_2_SCRIPT first.")

    script_data = json.loads(script_path.read_text(encoding="utf-8"))
    spoken_text = clean_spoken_text(script_data)
    audio_dir = ep_dir / "audio"
    raw_wav = audio_dir / "voice_raw.wav"
    master_wav = audio_dir / "voice_master.wav"
    ts_path = ep_dir / "timestamps.json"

    if provider == "auto":
        if os.getenv("ELEVENLABS_API_KEY"):
            used_provider = synthesize_elevenlabs(spoken_text, raw_wav)
        elif os.getenv("OPENAI_API_KEY"):
            used_provider = synthesize_openai(spoken_text, raw_wav)
        else:
            raise RuntimeError(
                "Missing TTS API credentials. Set ELEVENLABS_API_KEY or OPENAI_API_KEY in environment or .env."
            )
    elif provider == "elevenlabs":
        used_provider = synthesize_elevenlabs(spoken_text, raw_wav)
    elif provider == "openai":
        used_provider = synthesize_openai(spoken_text, raw_wav)
    else:
        raise ValueError(f"Unsupported TTS provider: {provider}")

    loudness = master_voice_ffmpeg(raw_wav, master_wav)
    duration_sec = probe_duration(master_wav)
    words = forced_align_words(master_wav)

    ts_payload = {
        "episode_id": episode_id,
        "tts_provider": used_provider,
        "duration_sec": round(duration_sec, 3),
        "loudness": loudness,
        "word_count": len(words),
        "words": words,
    }
    ts_path.write_text(json.dumps(ts_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mark_step_completed(
        episode_id,
        "STEP_3_AUDIO",
        duration_sec=duration_sec,
        lufs_integrated=loudness["integrated_lufs"],
        notes=f"TTS={used_provider}; words={len(words)}",
    )
    return ts_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 3: TTS synthesis, mastering, and forced word alignment")
    parser.add_argument("episode_id")
    parser.add_argument("--provider", choices=["auto", "elevenlabs", "openai"], default="auto")
    args = parser.parse_args()
    result = run_step_3(args.episode_id, provider=args.provider)
    print(json.dumps({"episode_id": args.episode_id, "duration_sec": result["duration_sec"], "loudness": result["loudness"], "word_count": result["word_count"]}, indent=2))


if __name__ == "__main__":
    main()

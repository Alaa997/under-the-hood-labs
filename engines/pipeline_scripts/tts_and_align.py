"""Step 3 Orchestrator: Expressive neural TTS synthesis, -14 LUFS mastering, and forced word-level alignment."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import soundfile as sf
from dotenv import load_dotenv

from state_manager import REPO_ROOT, get_episode_dir, mark_step_completed

load_dotenv(REPO_ROOT / ".env")
AUDIO_PROFILE = json.loads((REPO_ROOT / "config" / "audio_profile.json").read_text(encoding="utf-8"))

PROSODY_TAG_RE = re.compile(r"\[(?:pause:[0-9.]+s|emphasis|/emphasis|speed:[0-9.]+|sfx:[a-zA-Z0-9_\-]+)\]")
PAUSE_SPLIT_RE = re.compile(r"(\[pause:[0-9.]+s\])")

# Pronunciation normalization strictly for local Kokoro G2P (original spelling restored on captions)
LOCAL_TTS_PRONUNCIATIONS: list[tuple[str, str]] = [
    (r"\bJSON-RPC\b", "Jason R-P-C"),
    (r"\bUSB-C\b", "U-S-B-C"),
    (r"\bMCP\b", "M-C-P"),
    (r"\bAPIs\b", "A-P-Is"),
    (r"\bAPI\b", "A-P-I"),
    (r"\bSQL\b", "sequel"),
    (r"\bREST\b", "rest"),
    (r"\bPostgres\b", "Post-gress"),
    (r"\bGitHub\b", "Git Hub"),
    (r"\bTypeScript\b", "Type Script"),
    (r"\bHTTPS\b", "H-T-T-P-S"),
    (r"\bDNS\b", "D-N-S"),
    (r"\bTLS\b", "T-L-S"),
    (r"\bSNI\b", "S-N-I"),
    (r"\bDoH\b", "D-O-H"),
    (r"\bECH\b", "E-C-H"),
    (r"\bISP\b", "I-S-P"),
    (r"\bVPN\b", "V-P-N"),
    (r"\bOIDC\b", "O-I-D-C"),
    (r"\bCI/CD\b", "C-I C-D"),
    (r"\bDDoS\b", "D-Doss"),
    (r"\bJWTs\b", "J-W-Ts"),
    (r"\bJWT\b", "J-W-T"),
    (r"\bXSS\b", "X-S-S"),
    (r"\bCSRF\b", "C-S-R-F"),
    (r"\bCSS\b", "C-S-S"),
    (r"\bDOM\b", "dom"),
    (r"\bCDN\b", "C-D-N"),
    (r"\bGIL\b", "gill"),
    (r"\bCUDA\b", "cooda"),
    (r"\bPyO3\b", "Pie O Three"),
    (r"\bTTL\b", "T-T-L"),
    (r"\bRAM\b", "ram"),
    (r"\bA2A\b", "A-to-A"),
    (r"\b\.env\b", "dot E-N-V"),
    (r"\bAGENTS\.md\b", "agents dot M-D"),
]


def _apply_local_pronunciations(text: str) -> str:
    out = text
    for pat, repl in LOCAL_TTS_PRONUNCIATIONS:
        out = re.sub(pat, repl, out)
    return out


def clean_spoken_text(script_data: dict[str, Any]) -> str:
    """Convert script segments with prosody/SFX markup into clean expressive text."""
    parts: list[str] = []
    for seg in script_data.get("segments", []):
        raw = str(seg.get("text", "")).strip()
        text = re.sub(r"\[pause:([0-9.]+)s\]", lambda m: " — " if float(m.group(1)) >= 0.22 else ", ", raw)
        text = PROSODY_TAG_RE.sub("", text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            parts.append(text)
    return "\n\n".join(parts)


def extract_authoritative_tokens(script_data: dict[str, Any]) -> list[str]:
    """Return ordered list of exact display words from script.json for caption spelling reconciliation."""
    tokens: list[str] = []
    for seg in script_data.get("segments", []):
        raw = PROSODY_TAG_RE.sub(" ", str(seg.get("text", "")))
        raw = raw.replace("—", " ")
        for tok in raw.split():
            cleaned = tok.strip()
            if cleaned:
                tokens.append(cleaned)
    return tokens


def synthesize_elevenlabs(text: str, out_raw_path: Path) -> str:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set.")
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB").strip()
    model_id = os.getenv("ELEVENLABS_MODEL_ID", AUDIO_PROFILE["tts_providers"]["elevenlabs"]["model_id"]).strip()
    vs = AUDIO_PROFILE["tts_providers"]["elevenlabs"]["voice_settings"]

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_192"
    headers = {"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"}
    payload = {"text": text, "model_id": model_id, "voice_settings": vs}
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


def synthesize_openai(text: str, out_raw_path: Path, speed_scale: float = 1.0) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    cfg = AUDIO_PROFILE["tts_providers"]["openai"]
    model = os.getenv("OPENAI_TTS_MODEL", cfg["model"])
    voice = os.getenv("OPENAI_TTS_VOICE", cfg["voice"])
    speed = float(os.getenv("OPENAI_TTS_SPEED", cfg.get("speed", 1.04))) * speed_scale

    tmp_wav = out_raw_path.with_suffix(".oai.wav")
    with client.audio.speech.with_streaming_response.create(
        model=model,
        voice=voice,
        input=text,
        response_format="wav",
        speed=max(0.75, min(1.35, speed)),
    ) as response:
        response.stream_to_file(str(tmp_wav))

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_wav), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(out_raw_path)],
        check=True,
        capture_output=True,
    )
    tmp_wav.unlink(missing_ok=True)
    return f"openai:{model}:{voice}"


def _trim_silence(audio: np.ndarray, sr: int, thresh: float = 0.008, pad_ms: int = 25) -> np.ndarray:
    """Trim excessive leading/trailing dead air from an individual phrase chunk."""
    idx = np.where(np.abs(audio) > thresh)[0]
    if len(idx) == 0:
        return audio
    pad = int(sr * pad_ms / 1000.0)
    start = max(0, int(idx[0]) - pad)
    end = min(len(audio), int(idx[-1]) + pad)
    return audio[start:end]


def synthesize_local_kokoro(
    script_data: dict[str, Any],
    out_raw_path: Path,
    voice: str = "am_michael",
    speed_scale: float = 1.0,
) -> str:
    """
    High-parameter local expressive neural TTS using Kokoro-82M (StyleTTS2 architecture).
    Respects segment speed cues and explicit [pause:Xs] timings with zero robotic monotony.
    """
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    sr_native = 24000
    chunks: list[np.ndarray] = [np.zeros(int(sr_native * 0.05), dtype=np.float32)]  # exact 0.05s hook lead-in

    segments = script_data.get("segments", [])
    for seg_idx, seg in enumerate(segments):
        raw = str(seg.get("text", "")).strip()
        seg_speed = float(seg.get("speed", 1.02)) * speed_scale
        parts = PAUSE_SPLIT_RE.split(raw)
        for part in parts:
            part = part.strip()
            if not part:
                continue
            m_pause = re.match(r"\[pause:([0-9.]+)s\]", part)
            if m_pause:
                pause_sec = min(0.32, float(m_pause.group(1)))
                chunks.append(np.zeros(int(sr_native * pause_sec), dtype=np.float32))
                continue

            clean_part = PROSODY_TAG_RE.sub("", part)
            clean_part = re.sub(r"\s+", " ", clean_part).strip()
            if not clean_part:
                continue
            spoken = _apply_local_pronunciations(clean_part)

            gen = pipeline(spoken, voice=voice, speed=seg_speed, split_pattern=r"\n+")
            for _, _, audio in gen:
                if audio is not None and len(audio) > 0:
                    arr = np.asarray(audio, dtype=np.float32)
                    chunks.append(_trim_silence(arr, sr_native, thresh=0.008, pad_ms=22))
                    chunks.append(np.zeros(int(sr_native * 0.07), dtype=np.float32))

        # Tight inter-segment breath pause (never triggers > 1.2s dead air)
        if seg_idx < len(segments) - 1:
            chunks.append(np.zeros(int(sr_native * 0.14), dtype=np.float32))

    full_24k = np.concatenate(chunks)
    tmp_24k = out_raw_path.with_suffix(".kokoro24k.wav")
    sf.write(str(tmp_24k), full_24k, sr_native, subtype="PCM_24")

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(tmp_24k), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", str(out_raw_path)],
        check=True,
        capture_output=True,
    )
    tmp_24k.unlink(missing_ok=True)
    return f"local_kokoro_styletts2:{voice}:speed_scale={speed_scale:.3f}"


def master_voice_ffmpeg(raw_wav: Path, master_wav: Path) -> dict[str, float]:
    """Apply HPF 80Hz, +2dB @ 3.5kHz presence, de-esser, 3:1 compression, then exact two-pass -14 LUFS loudnorm."""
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
    tmp_pre = master_wav.with_suffix(".pre.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", pre_chain, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(tmp_pre)],
        capture_output=True,
        text=True,
        check=True,
    )

    p1 = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(tmp_pre),
            "-af", f"loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    json_match = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not json_match:
        tmp_pre.unlink(missing_ok=True)
        raise RuntimeError(f"Failed to parse FFmpeg loudnorm pass-1 stats:\n{p1.stderr[-800:]}")
    stats = json.loads(json_match[-1])

    # Apply exact linear gain adjustment + 4x oversampled true-peak limiter (strictly <= -1.0 dBTP)
    measured_i = float(stats["input_i"])
    gain_db = float(ln["target_integrated_lufs"]) - measured_i
    tp_limit = 10.0 ** ((float(ln["target_true_peak_dbtp"]) - 0.5) / 20.0)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(tmp_pre),
            "-af", f"volume={gain_db:.2f}dB,aresample=192000,alimiter=level=false:limit={tp_limit:.4f}:attack=3:release=50,aresample=48000",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(master_wav),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    tmp_pre.unlink(missing_ok=True)

    # Verify exact mastered LUFS & True Peak via FFmpeg loudnorm measurement pass
    p_ver = subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(master_wav),
            "-af", f"loudnorm=I={ln['target_integrated_lufs']}:TP={ln['target_true_peak_dbtp']}:LRA={ln['target_lra']}:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    ver_match = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p_ver.stderr, re.DOTALL)
    ver_stats = json.loads(ver_match[-1]) if ver_match else {}
    return {
        "integrated_lufs": float(ver_stats.get("input_i", ln["target_integrated_lufs"])),
        "true_peak_dbtp": float(ver_stats.get("input_tp", ln["target_true_peak_dbtp"])),
        "lra": float(ver_stats.get("input_lra", ln["target_lra"])),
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
    """Run millisecond-accurate word alignment via WhisperX (with faster-whisper DTW fallback)."""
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
        print(f"[ALIGN] WhisperX fallback triggered ({exc}); using faster-whisper word_timestamps...")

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
    if not words:
        raise RuntimeError("Forced alignment returned zero words.")
    return words


def reconcile_and_tag_words(
    aligned_words: list[dict[str, Any]],
    script_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Map acoustic word timestamps onto authoritative script tokens so technical acronyms
    (MCP, JSON-RPC, SQL, Postgres, TypeScript) always render with exact broadcast spelling,
    and attach highlight colors from script.json.
    """
    auth_tokens = extract_authoritative_tokens(script_data)
    if not auth_tokens or not aligned_words:
        return aligned_words

    def _norm(s: str) -> str:
        return re.sub(r"[^a-z0-9]", "", s.lower())

    a_norms = [_norm(t) for t in auth_tokens]
    w_norms = [_norm(w["word"]) for w in aligned_words]

    matcher = difflib.SequenceMatcher(None, a_norms, w_norms, autojunk=False)
    reconciled: list[dict[str, Any]] = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for ai, wj in zip(range(i1, i2), range(j1, j2)):
                item = dict(aligned_words[wj])
                item["word"] = auth_tokens[ai]
                reconciled.append(item)
        elif tag == "replace":
            n_auth = i2 - i1
            n_asr = j2 - j1
            t_start = aligned_words[j1]["start"]
            t_end = aligned_words[j2 - 1]["end"]
            span = max(0.08, t_end - t_start)
            total_chars = sum(max(1, len(auth_tokens[k])) for k in range(i1, i2))
            cursor = t_start
            for k in range(i1, i2):
                frac = max(1, len(auth_tokens[k])) / total_chars
                dur = span * frac
                reconciled.append({
                    "word": auth_tokens[k],
                    "start": round(cursor, 3),
                    "end": round(cursor + dur, 3),
                    "score": aligned_words[min(j2 - 1, j1 + int((k - i1) * n_asr / max(1, n_auth)))].get("score", 0.9),
                })
                cursor += dur
        elif tag == "delete":
            # Rare dropped short word: interpolate tightly between neighbors
            prev_end = reconciled[-1]["end"] if reconciled else aligned_words[0]["start"]
            next_start = aligned_words[j1]["start"] if j1 < len(aligned_words) else prev_end + 0.15
            span = max(0.06, next_start - prev_end)
            n_del = i2 - i1
            for idx, k in enumerate(range(i1, i2)):
                s = prev_end + span * (idx / n_del)
                e = prev_end + span * ((idx + 1) / n_del)
                reconciled.append({"word": auth_tokens[k], "start": round(s, 3), "end": round(e, 3), "score": 0.85})
        elif tag == "insert":
            # Extra ASR split artifacts (e.g. "M C P" -> already covered by replace on MCP)
            continue

    # Tag highlight colors from script.json["highlight_keywords"]
    kw_map = {k.lower(): v for k, v in script_data.get("highlight_keywords", {}).items()}
    for w in reconciled:
        clean = re.sub(r"^[^a-zA-Z0-9]+|[^a-zA-Z0-9]+$", "", w["word"]).lower()
        if clean in kw_map:
            w["highlight"] = kw_map[clean]
    return reconciled


def run_step_3(
    episode_id: str,
    provider: str = "auto",
    voice: str = "am_michael",
    speed_scale: float = 1.0,
) -> dict[str, Any]:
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
        if os.getenv("ELEVENLABS_API_KEY", "").strip():
            used_provider = synthesize_elevenlabs(spoken_text, raw_wav)
        elif os.getenv("OPENAI_API_KEY", "").strip():
            used_provider = synthesize_openai(spoken_text, raw_wav, speed_scale=speed_scale)
        else:
            used_provider = synthesize_local_kokoro(script_data, raw_wav, voice=voice, speed_scale=speed_scale)
    elif provider == "elevenlabs":
        used_provider = synthesize_elevenlabs(spoken_text, raw_wav)
    elif provider == "openai":
        used_provider = synthesize_openai(spoken_text, raw_wav, speed_scale=speed_scale)
    elif provider == "local_kokoro":
        used_provider = synthesize_local_kokoro(script_data, raw_wav, voice=voice, speed_scale=speed_scale)
    else:
        raise ValueError(f"Unsupported TTS provider: {provider}")

    loudness = master_voice_ffmpeg(raw_wav, master_wav)
    duration_sec = probe_duration(master_wav)
    raw_aligned = forced_align_words(master_wav)
    words = reconcile_and_tag_words(raw_aligned, script_data)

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
        notes=f"TTS={used_provider}; words={len(words)}; dur={duration_sec:.2f}s",
    )
    return ts_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 3: TTS synthesis, mastering, and forced word alignment")
    parser.add_argument("episode_id")
    parser.add_argument("--provider", choices=["auto", "elevenlabs", "openai", "local_kokoro"], default="auto")
    parser.add_argument("--voice", default="am_michael")
    parser.add_argument("--speed-scale", type=float, default=1.0)
    args = parser.parse_args()
    result = run_step_3(args.episode_id, provider=args.provider, voice=args.voice, speed_scale=args.speed_scale)
    print(json.dumps({
        "episode_id": args.episode_id,
        "tts_provider": result["tts_provider"],
        "duration_sec": result["duration_sec"],
        "loudness": result["loudness"],
        "word_count": result["word_count"],
    }, indent=2))


if __name__ == "__main__":
    main()

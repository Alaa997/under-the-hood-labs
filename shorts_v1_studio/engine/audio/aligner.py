"""Word-level audio-text forced alignment using faster-whisper + caption token reconciliation."""

from __future__ import annotations

import json
import os
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy import signal

try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass


def _norm_token(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", word.lower())


def _reconcile_words_to_caption(
    whisper_words: list[dict[str, Any]],
    caption_text: str,
    beat_start: float,
    speech_end: float,
) -> list[dict[str, Any]]:
    """Map acoustic Whisper timestamps onto crisp display caption tokens with zero drift."""
    display_tokens = caption_text.split()
    if not display_tokens:
        return []

    if not whisper_words:
        # Proportional fallback by character weight
        weights = [max(len(_norm_token(t)), 2) for t in display_tokens]
        total_w = sum(weights)
        dur = max(speech_end - beat_start, 0.2)
        cur = beat_start
        out = []
        for tok, w in zip(display_tokens, weights):
            seg_d = dur * (w / total_w)
            out.append({"word": tok, "start": round(cur, 3), "end": round(cur + seg_d, 3)})
            cur += seg_d
        return out

    w_norms = [_norm_token(w["word"]) for w in whisper_words]
    d_norms = [_norm_token(t) for t in display_tokens]

    matcher = SequenceMatcher(None, d_norms, w_norms, autojunk=False)
    mapped: list[tuple[float | None, float | None]] = [(None, None)] * len(display_tokens)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(i2 - i1):
                w = whisper_words[j1 + offset]
                mapped[i1 + offset] = (w["start"], w["end"])
        elif tag == "replace":
            span_start = whisper_words[j1]["start"]
            span_end = whisper_words[j2 - 1]["end"]
            sub_toks = display_tokens[i1:i2]
            weights = [max(len(_norm_token(t)), 2) for t in sub_toks]
            tot = sum(weights)
            cur = span_start
            for k, w in enumerate(weights):
                seg = (span_end - span_start) * (w / tot)
                mapped[i1 + k] = (cur, cur + seg)
                cur += seg

    # Interpolate any unmapped display tokens (e.g. punctuation-only '—' or acronyms)
    for idx in range(len(display_tokens)):
        if mapped[idx][0] is not None:
            continue
        # Find nearest previous end and next start
        prev_end = beat_start
        for p in range(idx - 1, -1, -1):
            if mapped[p][1] is not None:
                prev_end = mapped[p][1]  # type: ignore[assignment]
                break
        next_start = speech_end
        next_idx = len(display_tokens)
        for n in range(idx + 1, len(display_tokens)):
            if mapped[n][0] is not None:
                next_start = mapped[n][0]  # type: ignore[assignment]
                next_idx = n
                break
        gap_count = next_idx - idx
        span = max(next_start - prev_end, 0.04 * gap_count)
        step = span / gap_count
        mapped[idx] = (prev_end, min(speech_end, prev_end + step))

    # Build monotonic, clean word records
    result: list[dict[str, Any]] = []
    last_end = beat_start
    for tok, (s, e) in zip(display_tokens, mapped):
        st = max(beat_start, float(s if s is not None else last_end))
        en = max(st + 0.04, float(e if e is not None else st + 0.12))
        en = min(en, speech_end + 0.08)
        result.append({"word": tok, "start": round(st, 3), "end": round(en, 3)})
        last_end = en

    return result


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _fmt_vtt_time(sec: float) -> str:
    return _fmt_srt_time(sec).replace(",", ".")


def _group_caption_phrases(words: list[dict[str, Any]], max_words: int = 4, max_chars: int = 24) -> list[dict[str, Any]]:
    """Chunk words into punchy, high-retention 2-4 word visual caption lines."""
    phrases: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []

    def flush() -> None:
        nonlocal buf
        if not buf:
            return
        phrases.append(
            {
                "text": " ".join(w["word"] for w in buf),
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "words": buf,
            }
        )
        buf = []

    for w in words:
        tok = w["word"]
        if tok == "—":
            flush()
            continue
        candidate_len = sum(len(x["word"]) for x in buf) + len(buf) + len(tok)
        if buf and (len(buf) >= max_words or candidate_len > max_chars):
            flush()
        buf.append(w)
        if tok.endswith((".", "?", "!", ":", ",")) and len(buf) >= 2:
            flush()
    flush()
    return phrases


def align_episode(manifest_path: Path) -> dict[str, Any]:
    """Run per-beat faster-whisper word timestamp extraction and build master timeline.json."""
    from faster_whisper import WhisperModel

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ep_dir = manifest_path.parent.parent
    model_name = os.getenv("WHISPER_MODEL", "small.en")
    device = os.getenv("WHISPER_DEVICE", "cpu")
    compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

    print(f"[ALIGN] Loading faster-whisper '{model_name}' ({device}/{compute_type})...")
    model = WhisperModel(model_name, device=device, compute_type=compute_type)

    all_words: list[dict[str, Any]] = []
    all_phrases: list[dict[str, Any]] = []
    aligned_beats: list[dict[str, Any]] = []

    for beat in manifest["beats"]:
        wav_path = beat["wav_path"]
        b_start = float(beat["start_sec"])
        b_speech_end = float(beat["speech_end_sec"])

        # Decode directly via soundfile + polyphase resample to 16 kHz (bypasses PyAV version drift)
        audio_arr, sr = sf.read(wav_path, dtype="float32")
        if audio_arr.ndim > 1:
            audio_arr = np.mean(audio_arr, axis=1)
        if sr != 16000:
            gcd = int(np.gcd(16000, sr))
            audio_16k = signal.resample_poly(audio_arr, 16000 // gcd, sr // gcd).astype(np.float32)
        else:
            audio_16k = audio_arr.astype(np.float32)

        segments, _ = model.transcribe(
            audio_16k,
            language="en",
            word_timestamps=True,
            initial_prompt=beat["caption_text"],
            beam_size=5,
            vad_filter=False,
        )

        whisper_words: list[dict[str, Any]] = []
        for seg in segments:
            if not seg.words:
                continue
            for w in seg.words:
                whisper_words.append(
                    {
                        "word": w.word.strip(),
                        "start": round(b_start + float(w.start), 3),
                        "end": round(b_start + float(w.end), 3),
                    }
                )

        reconciled = _reconcile_words_to_caption(
            whisper_words,
            beat["caption_text"],
            b_start,
            b_speech_end,
        )

        # Mark highlighted technical terms for +-100ms visual triggers
        hl_terms = [t.lower() for t in beat.get("highlight_terms", [])]
        for w in reconciled:
            norm = _norm_token(w["word"])
            w["highlight"] = any(
                norm and (norm == _norm_token(term) or norm in [_norm_token(p) for p in term.split()])
                for term in hl_terms
            )
            w["beat_id"] = beat["id"]

        phrases = _group_caption_phrases(reconciled)
        all_words.extend(reconciled)
        all_phrases.extend(phrases)

        aligned_beats.append(
            {
                **beat,
                "words": reconciled,
                "phrases": phrases,
            }
        )
        print(f"  [ALIGN] {beat['id']}: {len(reconciled)} words aligned ({len(phrases)} caption groups)")

    fps = int(manifest["target_fps"])
    timeline = {
        **manifest,
        "total_frames": int(round(manifest["total_duration_sec"] * fps)),
        "beats": aligned_beats,
        "words": all_words,
        "phrases": all_phrases,
    }

    timeline_path = ep_dir / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    # Export .srt and .vtt subtitle deliverables
    srt_lines: list[str] = []
    vtt_lines: list[str] = ["WEBVTT", ""]
    for idx, ph in enumerate(all_phrases, start=1):
        srt_lines.extend(
            [
                str(idx),
                f"{_fmt_srt_time(ph['start'])} --> {_fmt_srt_time(ph['end'])}",
                ph["text"],
                "",
            ]
        )
        vtt_lines.extend(
            [
                f"{_fmt_vtt_time(ph['start'])} --> {_fmt_vtt_time(ph['end'])}",
                ph["text"],
                "",
            ]
        )

    (ep_dir / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    (ep_dir / "subtitles.vtt").write_text("\n".join(vtt_lines), encoding="utf-8")
    print(f"[ALIGN] Saved timeline.json, subtitles.srt, subtitles.vtt ({len(all_words)} total words)")
    return timeline

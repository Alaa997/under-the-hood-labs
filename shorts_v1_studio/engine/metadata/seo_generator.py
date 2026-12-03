"""Topic-agnostic automated SEO, E-E-A-T descriptions, chapters, and monetization metadata."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def _fmt_mmss(sec: float) -> str:
    s = int(round(max(0.0, sec)))
    m, rem = divmod(s, 60)
    return f"{m:02d}:{rem:02d}"


NOISE_TAGS = {
    "the hook", "takeaway", "takeaway & next step", "full lab & playlist", "next step",
    "stop", "calling", "virtual", "eating", "entire", "normal", "regular", "system",
    "heavy", "tiny", "hard", "noisy", "shared", "single", "modern", "common",
}


def _extract_tags(timeline: dict[str, Any]) -> list[str]:
    base_tags: list[str] = []
    seen: set[str] = set()

    def add(tag: str) -> None:
        clean = re.sub(r"\s+", " ", tag).strip(" .,?!:;()[]{}")
        low = clean.lower()
        if len(clean) >= 2 and low not in seen and low not in NOISE_TAGS and len(clean.split()) <= 4:
            seen.add(low)
            base_tags.append(clean)

    # Prefer curated topic tags when supplied in the brief/script
    for t in timeline.get("custom_tags") or []:
        add(str(t))

    idea_clean = re.sub(r"\([^)]*\)", "", str(timeline.get("idea") or timeline.get("title") or "")).strip()
    if len(idea_clean.split()) <= 5:
        add(idea_clean)

    for beat in timeline.get("beats", []):
        for term in beat.get("highlight_terms", []):
            add(term)

    for generic in [
        "software engineering",
        "system design",
        "backend engineering",
        "computer science",
        "programming",
    ]:
        add(generic)
    return base_tags[:16]


def _make_hashtags(tags: list[str], timeline: dict[str, Any]) -> list[str]:
    custom = timeline.get("custom_hashtags") or []
    if custom:
        return [h if h.startswith("#") else f"#{h}" for h in custom[:6]]
    out: list[str] = []
    seen: set[str] = set()
    for t in tags:
        compact = re.sub(r"[^A-Za-z0-9]", "", t)
        if 2 <= len(compact) <= 22 and compact.lower() not in seen and compact.lower() not in NOISE_TAGS:
            seen.add(compact.lower())
            out.append(f"#{compact}")
        if len(out) >= 5:
            break
    return out


def build_metadata(timeline_path: Path, final_video_path: Path, thumbnail_path: Path) -> dict[str, Any]:
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    ep_dir = timeline_path.parent
    title = timeline.get("title") or timeline.get("idea") or timeline["episode_id"]
    idea = timeline.get("idea") or title
    series = timeline.get("series", "Software Architecture: Novice to Architect")
    dur = float(timeline["total_duration_sec"])
    is_short = str(timeline.get("format", "short_9x16")).startswith("short")

    chapters: list[dict[str, Any]] = []
    for beat in timeline["beats"]:
        ch = beat["chapter"]
        if not chapters or chapters[-1]["title"] != ch:
            chapters.append(
                {
                    "timestamp": _fmt_mmss(float(beat["start_sec"])),
                    "start_sec": round(float(beat["start_sec"]), 2),
                    "title": ch,
                }
            )

    chapter_block = "\n".join(f"{c['timestamp']} — {c['title']}" for c in chapters)
    citations = timeline.get("technical_citations") or [f"Primary documentation & architecture specs for {idea}"]
    citations_block = "\n".join(f"• {c}" for c in citations)

    hook_summary = " ".join(b.get("caption_text", "") for b in timeline["beats"][:2]).strip()
    tags = _extract_tags(timeline)
    hashtags = _make_hashtags(tags, timeline)

    # Grab any terminal verification command from the beats
    cli_cmd = None
    for b in timeline["beats"]:
        vd = b.get("visual_data") or {}
        if isinstance(vd, dict) and vd.get("command"):
            cli_cmd = vd["command"]
            break

    cli_line = f"• Verify live in your terminal: `{cli_cmd}`\n" if cli_cmd else ""

    description = (
        f"{hook_summary}\n\n"
        f"In this visual architecture breakdown of {idea}, we step through the real under-the-hood "
        "mechanisms with custom vector diagrams, state inspections, and concrete production takeaways.\n\n"
        "⏱️ CHAPTERS\n"
        f"{chapter_block}\n\n"
        "🛠️ COMPANION LAB & RESOURCES\n"
        f"• Free Runnable Lab & Architecture Cheat Sheet for {idea}: [GitHub Repo Link]\n"
        f"• Full Progressive Playlist ({timeline.get('playlist_level', 'Novice -> Architect')}): {series}\n"
        f"{cli_line}\n"
        "📚 PRIMARY SPECIFICATIONS & SOURCES (E-E-A-T)\n"
        f"{citations_block}\n\n"
        f"{' '.join(hashtags)}"
    )

    title_variations = [
        f"{title}",
        f"{idea} — What Actually Happens Under the Hood",
        f"Why Most Developers Misunderstand {idea} (Visual Breakdown)",
        f"{idea} Explained Visually in {int(round(dur))} Seconds" if is_short else f"Complete Guide to {idea} (Architecture Deep-Dive)",
        f"Stop Guessing {idea}: The Real Mechanism + Live Proof",
    ]

    metadata = {
        "episode_id": timeline["episode_id"],
        "idea": idea,
        "format": timeline["format"],
        "duration_sec": dur,
        "monetization_compliance": {
            "tiktok_creator_rewards_eligible": (61.0 <= dur <= 180.0) if is_short else False,
            "youtube_shorts_3min_eligible": (dur <= 180.0) if is_short else False,
            "youtube_long_form_eligible": not is_short,
            "transformative_originality": "First-principles technical script, bespoke data-driven Manim & Remotion animations, original mastered audio.",
            "loudness_standard": "-14 LUFS EBU R128",
        },
        "title_variations_ctr": title_variations,
        "selected_title": title_variations[0],
        "description": description,
        "chapters": chapters,
        "tags": tags,
        "hashtags": hashtags,
        "playlist": {
            "name": series,
            "tier": timeline.get("playlist_level", "Novice -> Intermediate -> Architect"),
            "companion_bridge": f"Companion {'Long-Form Deep-Dive' if is_short else 'Short-Form Discovery Cut'} for {idea}",
        },
        "deliverables": {
            "final_video": str(final_video_path),
            "thumbnail": str(thumbnail_path),
            "subtitles_srt": str(ep_dir / "subtitles.srt"),
            "subtitles_vtt": str(ep_dir / "subtitles.vtt"),
            "timeline_json": str(timeline_path),
        },
        "technical_citations": citations,
    }

    out_path = ep_dir / "metadata.json"
    out_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"[META] Generated {out_path}")
    return metadata

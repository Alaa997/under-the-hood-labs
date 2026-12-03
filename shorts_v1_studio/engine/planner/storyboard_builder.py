"""Universal Educational Video Storyboard Planner.

Takes a user's topic/idea + optional steps + optional custom transcript and compiles a
complete, broadcast-grade, data-driven `script.json` with:
- Atomic visual beats (2-6s cadence for Short-Form, chaptered modules for Long-Form)
- Prosody-tuned `tts_text` and display-accurate `caption_text`
- Concrete `visual_template` + rich structured `visual_data` for Manim & Remotion
- Keyframe SFX cues, camera motions, highlight keywords, and custom thumbnail specs

Supports two modes automatically:
1. LLM Director Mode (when GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY is set in .env)
2. Offline Heuristic Compiler Mode (100% local, zero API keys required)
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

UNIVERSAL_TEMPLATES = [
    "title_hook",
    "live_feed",
    "manim_flow",
    "manim_shield",
    "manim_layers",
    "manim_tree",
    "manim_transform",
    "code_diff",
    "split_contrast",
    "inspector",
    "terminal",
    "steps_roadmap",
    "cta_card",
]

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "your", "into", "about", "what",
    "when", "where", "which", "while", "how", "why", "they", "them", "their", "there",
    "here", "just", "only", "still", "even", "actually", "every", "inside", "outside",
    "under", "over", "then", "than", "also", "very", "more", "most", "some", "have",
    "has", "had", "does", "doesn", "don", "can", "will", "would", "should", "could",
    "not", "but", "are", "was", "were", "been", "being", "you", "our", "its", "all",
    "each", "both", "one", "two", "three", "first", "second", "third", "step", "steps",
    "make", "makes", "made", "uses", "using", "used", "need", "needs", "like", "know",
    "think", "thinks", "real", "true", "work", "works", "working", "way", "ways",
    "entire", "normal", "heavy", "regular", "shared", "tiny", "hard", "noisy",
    "lightweight", "underneath", "before", "after", "never", "always", "calling",
    "believe", "magic", "exact", "single", "modern", "common", "itself", "yourself",
    "milliseconds", "seconds", "gigabytes", "starts", "boots", "eating", "skips",
    "owns", "give", "gives", "lock", "down", "grab", "hands", "stop", "because",
}


def slugify(text: str, max_len: int = 44) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return (s[:max_len].rstrip("_")) or "episode"


def parse_steps_input(raw_steps: str | list[str] | None) -> list[str]:
    """Parse steps from a file path, pipe/newline/numbered list, or list of strings."""
    if not raw_steps:
        return []
    if isinstance(raw_steps, list):
        return [s.strip() for s in raw_steps if s.strip()]
    p = Path(raw_steps)
    if len(raw_steps) < 260 and p.exists() and p.is_file():
        content = p.read_text(encoding="utf-8")
    else:
        content = raw_steps

    # Support pipe-separated inline lists or newline/numbered/bulleted lists
    if "\n" not in content and "|" in content:
        parts = content.split("|")
    else:
        parts = content.splitlines()

    cleaned: list[str] = []
    for line in parts:
        line = re.sub(r"^\s*(?:[-*•]|\d+[.):])\s*", "", line).strip()
        if line:
            cleaned.append(line)
    return cleaned


def load_text_or_file(raw_text: str | None) -> str:
    if not raw_text:
        return ""
    p = Path(raw_text)
    if len(raw_text) < 260 and p.exists() and p.is_file():
        return p.read_text(encoding="utf-8").strip()
    return raw_text.strip()


def _extract_tech_terms(text: str, max_terms: int = 4) -> list[str]:
    """Pull crisp technical terms/acronyms/identifiers for +-100ms highlight pulses."""
    tokens = re.findall(r"[A-Za-z0-9_./:-]{2,}", text)
    scored: list[tuple[int, str]] = []
    seen: set[str] = set()
    for tok in tokens:
        clean = tok.strip(".,?!:;()[]\"'")
        low = clean.lower()
        if len(clean) < 2 or low in STOPWORDS or low in seen:
            continue
        score = 0
        if clean.isupper() and len(clean) >= 2:
            score += 5  # Acronyms: API, CPU, RAM, TLS, DNS, SQL, VM, PID
        if any(ch in clean for ch in ("-", "_", "/", ":", ".")):
            score += 4  # Identifiers/flags/versions
        if any(ch.isdigit() for ch in clean):
            score += 3
        if clean[0].isupper() and len(clean) >= 4:
            score += 2
        if len(clean) >= 6:
            score += 1
        if score > 0:
            seen.add(low)
            scored.append((score, clean))
    scored.sort(key=lambda x: (-x[0], len(x[1])))
    picks = [t for _, t in scored[:max_terms]]
    if not picks:
        words = [w.strip(".,?!:") for w in text.split() if len(w.strip(".,?!:")) >= 5 and w.lower() not in STOPWORDS]
        picks = words[:2]
    return picks


def _tts_friendly(text: str) -> str:
    """Convert tricky technical punctuation/flags into smooth human-spoken TTS text."""
    out = text
    out = re.sub(r"--([a-zA-Z0-9-]+)", lambda m: f"dash dash {m.group(1).replace('-', ' ')}", out)
    out = re.sub(r"\b(\d+)\.(\d+)\b", r"\1 point \2", out)
    out = out.replace("->", " to ").replace("→", " to ").replace(" & ", " and ")
    out = out.replace("O(log n)", "big O of log N").replace("O(1)", "big O of one").replace("O(n)", "big O of N")
    out = out.replace("HTTP/3", "H-T-T-P three").replace("HTTP/2", "H-T-T-P two").replace("HTTP/1.1", "H-T-T-P one point one")
    out = out.replace("cgroups", "C-groups").replace("OverlayFS", "Overlay F-S")
    out = out.replace("PID", "P-I-D").replace("SNI", "S-N-I").replace("ECH", "E-C-H")
    out = out.replace("JWTs", "J-W-Ts").replace("JWT", "J-W-T").replace("XSS", "X-S-S")
    out = out.replace("gRPC", "G-R-P-C").replace("GraphQL", "Graph Q-L").replace("SQL", "S-Q-L")
    out = out.replace("Nginx", "Engine-X").replace("NGINX", "Engine-X")
    out = out.replace("TTL", "T-T-L").replace("CDN", "C-D-N").replace("API", "A-P-I").replace("APIs", "A-P-Is")
    out = out.replace("HttpOnly", "H-T-T-P Only").replace("SameSite", "Same Site")
    out = out.replace("localStorage", "local storage").replace("kubectl", "kube-control")
    out = out.replace("B-Tree", "B tree").replace("B-Trees", "B trees")
    out = out.replace("QUIC", "Quick").replace("Protobuf", "Proto-buff").replace("protobuf", "proto-buff")
    out = re.sub(r"\s+", " ", out).strip()
    return out


def _split_transcript_into_beats(transcript: str) -> list[str]:
    """Split an arbitrary transcript into punchy 10-22 word visual beats for 2-6s pacing."""
    # First respect explicit paragraph or pipe delimiters if present
    raw_paras = [p.strip() for p in re.split(r"\n\s*\n|\n", transcript) if p.strip()]
    sentences: list[str] = []
    for para in raw_paras:
        # Split on sentence boundaries while keeping abbreviations intact
        parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'`])", para)
        sentences.extend([s.strip() for s in parts if s.strip()])

    beats: list[str] = []
    buf: list[str] = []
    buf_words = 0

    for sent in sentences:
        w_cnt = len(sent.split())
        # Keep short punchy hook/twist sentences standalone if they already have >= 6 words
        if not buf and w_cnt >= 9:
            # If sentence is very long (>24 words), split at a natural clause boundary
            if w_cnt > 25:
                clauses = re.split(r"(?<=[,;—:])\s+", sent)
                c_buf: list[str] = []
                c_cnt = 0
                for cl in clauses:
                    cw = len(cl.split())
                    if c_buf and c_cnt + cw > 21:
                        beats.append(" ".join(c_buf))
                        c_buf = [cl]
                        c_cnt = cw
                    else:
                        c_buf.append(cl)
                        c_cnt += cw
                if c_buf:
                    beats.append(" ".join(c_buf))
            else:
                beats.append(sent)
            continue

        if buf and (buf_words + w_cnt > 21):
            beats.append(" ".join(buf))
            buf = [sent]
            buf_words = w_cnt
        else:
            buf.append(sent)
            buf_words += w_cnt

    if buf:
        if len(beats) > 0 and buf_words <= 4:
            beats[-1] = f"{beats[-1]} {' '.join(buf)}"
        else:
            beats.append(" ".join(buf))

    return beats


def _extract_cli_command(text: str, idea: str) -> tuple[str, list[str]]:
    """Detect any command/code snippet in beat text or synthesize an authentic CLI example."""
    m = re.search(r"`([^`]{4,80})`", text)
    if m:
        cmd = m.group(1)
        return cmd, ["status=OK", "verified=true"]
    low = f"{idea} {text}".lower()
    if "dns" in low:
        return (
            "dig +trace +nodnssec api.github.com",
            [
                ".               NS  a.root-servers.net  (Root)",
                "com.            NS  a.gtld-servers.net  (TLD)",
                "github.com.     NS  dns1.p08.nsone.net  (Auth)",
                "api.github.com. A   140.82.121.6  TTL=60  [12ms]",
            ],
        )
    if "quic" in low or "udp" in low or "http/3" in low or "tcp" in low:
        return (
            "curl --http3 -sI -w 'proto=%{http_version} tls=%{time_appconnect}s\\n' https://cloudflare.com",
            [
                "HTTP/3 200  (QUIC over UDP :443)",
                "handshake=1-RTT  (0-RTT on resume)",
                "streams=MULTIPLEXED  (zero head-of-line blocking)",
                "proto=3  tls=0.038s  [2.4x FASTER]",
            ],
        )
    if "reverse proxy" in low or "load balancer" in low or "nginx" in low:
        return (
            "curl -sI https://app.example.com | grep -iE 'server|x-upstream|via'",
            [
                "server: nginx/1.27 (Reverse Proxy Edge)",
                "x-upstream-pool: backend-node-02:8080",
                "x-cache-status: HIT  (TLS terminated at edge)",
                "backend_ip=HIDDEN  health=3/3 UP",
            ],
        )
    if "kubernetes" in low or "k8s" in low:
        return (
            "kubectl get pods -l app=payments -o wide",
            [
                "NAME              READY   STATUS    NODE",
                "payments-7f9b-a1  1/1     Running   worker-01",
                "payments-7f9b-c4  1/1     Running   worker-02",
                "Reconciler: desired=3 actual=3 [SELF-HEALED]",
            ],
        )
    if "jwt" in low or "session" in low or "cookie" in low or "auth" in low:
        return (
            "curl -sI https://api.example.com/login | grep -i set-cookie",
            [
                "Set-Cookie: sid=9f8a2c7e; HttpOnly; Secure; SameSite=Strict",
                "js_document_cookie=BLOCKED (XSS safe)",
                "server_revoke=INSTANT (Redis session store)",
                "auth_posture=HARDENED",
            ],
        )
    if "grpc" in low or "graphql" in low or "rest" in low:
        return (
            "grpcurl -d '{\"user_id\":42}' api.internal:443 orders.v1/GetOrder",
            [
                "transport=HTTP/2  encoding=Protobuf (binary)",
                "payload_size=28 bytes (vs 194 bytes JSON)",
                "schema=order.proto (strictly typed contract)",
                "latency_p99=0.8ms  [7x SMALLER]",
            ],
        )
    if "redis" in low or "cache" in low:
        return (
            "redis-cli --intrinsic-latency 3 && redis-cli INFO stats | grep hits",
            [
                "storage=RAM (single-threaded epoll event loop)",
                "keyspace_hits=984210  keyspace_misses=15790",
                "hit_ratio=98.4%  eviction=allkeys-lru",
                "avg_latency=0.18ms  [1,000,000+ OPS/SEC]",
            ],
        )
    if "docker" in low or "container" in low:
        return (
            "docker inspect --format '{{.State.Pid}} {{.GraphDriver.Name}}' web-app",
            [
                "host_pid=14892  container_pid=1",
                "driver=overlay2  (copy-on-write)",
                "cgroup_v2=/sys/fs/cgroup/docker/web-app",
                "vm_hypervisor=NONE (shared host Linux kernel)",
            ],
        )
    if "index" in low or "sql" in low or "postgres" in low or "b-tree" in low or "database" in low:
        return (
            "EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM users WHERE email = 'dev@io';",
            [
                "Index Scan using idx_users_email on users",
                "Buffers: shared hit=3 (vs 14,820 Seq Scan)",
                "Planning Time: 0.092 ms",
                "Execution Time: 0.041 ms  [340x FASTER]",
            ],
        )
    if "git" in low:
        return (
            "git cat-file -p HEAD && git rev-parse --short HEAD",
            [
                "tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904",
                "parent 9cd6d61 (content-addressed SHA snapshot)",
                "object_store=.git/objects/zlib-compressed",
                "integrity=VERIFIED",
            ],
        )
    if "kubernetes" in low or "k8s" in low:
        return (
            "kubectl get pods -o wide && kubectl describe pod api-7f9b",
            [
                "NAME       READY   STATUS    NODE",
                "api-7f9b   1/1     Running   worker-node-02",
                "Reconciler: desired=3 actual=3",
                "control_loop=CONVERGED",
            ],
        )
    if "https" in low or "tls" in low or "sni" in low:
        return (
            "curl --ech hard https://crypto.cloudflare.com/cdn-cgi/trace",
            [
                "http=http/3",
                "tls=TLSv1.3",
                "sni=encrypted",
                "verified=END_TO_END_SEALED",
            ],
        )
    slug = slugify(idea, 24).replace("_", "-")
    return (
        f"inspect --trace --verbose {slug}",
        [
            f"target={slug}",
            "latency_p99=1.4ms",
            "architecture=VERIFIED",
            "status=READY",
        ],
    )


def _clip_phrase(text: str, max_chars: int) -> str:
    """Truncate cleanly on whole-word boundaries without trailing punctuation or broken parens."""
    s = re.sub(r"\s*\([^)]*$", "", text.strip())
    s = re.sub(r"\s+", " ", s).strip(" :-—(,")
    if len(s) <= max_chars:
        return s
    words = s.split()
    out: list[str] = []
    cur = 0
    for w in words:
        extra = len(w) + (1 if out else 0)
        if cur + extra > max_chars:
            break
        out.append(w)
        cur += extra
    return (" ".join(out) if out else s[:max_chars]).rstrip(" :-—(,.")


def _short_title(text: str, max_words: int = 4, max_chars: int = 34) -> str:
    clean = re.sub(r"\([^)]*\)", "", text)
    clean = re.sub(r"^(?:step\s*\d+[:.-]?|myth[:.-]?|fix[:.-]?|leak\s*\d+[:.-]?)\s*", "", clean, flags=re.I)
    words = clean.split()
    return _clip_phrase(" ".join(words[:max_words]), max_chars) or "Architecture"


def _build_visual_data(
    template: str,
    idea: str,
    beat_text: str,
    chapter: str,
    terms: list[str],
    steps: list[str],
    beat_idx: int,
    total_beats: int,
    series: str,
) -> dict[str, Any]:
    """Build rich, topic-specific structured visual_data for any universal template."""
    t0 = terms[0] if len(terms) > 0 else _short_title(idea, 2)
    t1 = terms[1] if len(terms) > 1 else "Runtime"
    t2 = terms[2] if len(terms) > 2 else "Kernel"
    t3 = terms[3] if len(terms) > 3 else "Output"

    if template == "title_hook":
        short_idea = _short_title(idea, 4, 24)
        slug_bar = _clip_phrase(slugify(idea, 40).replace("_", "-").replace("-", " "), 24).replace(" ", "-")
        return {
            "eyebrow_before": "WHAT MOST DEVELOPERS ASSUME",
            "eyebrow_after": "⚠ REALITY CHECK · UNDER THE HOOD",
            "bar_prefix": "arch://",
            "bar_text": slug_bar,
            "meta_right": _clip_phrase(chapter.upper(), 22),
            "left_label": "SURFACE MODEL",
            "left_value": short_idea,
            "right_label": "ACTUAL MECHANISM",
            "right_before": "Simple... right?",
            "right_after": f"{_clip_phrase(t0.upper(), 14)} EXPOSED",
            "stamp_text": f"HOW {t0.upper()} REALLY WORKS" if len(t0) <= 12 else "LOOK UNDER THE HOOD",
            "trigger_word": terms[-1] if terms else "",
        }

    if template == "live_feed":
        rows = []
        source_items = steps[:4] if len(steps) >= 3 else [
            f"Inspect {t0} runtime boundary",
            f"Trace {t1} execution path",
            f"Measure {t2} overhead & latency",
            f"Verify {t3} state invariants",
        ]
        for idx, item in enumerate(source_items[:4]):
            rows.append(
                {
                    "primary": _short_title(item, 6),
                    "meta": f"00:0{idx + 1}.{(idx + 2) * 147} · STEP {idx + 1}",
                    "tag": (terms[idx % len(terms)] if terms else f"S0{idx + 1}").upper()[:12],
                    "alert": idx == 0,
                }
            )
        return {
            "header_title": f"{_short_title(idea, 3).upper()} · LIVE TRACE",
            "header_sub": f"TELEMETRY STREAM · {chapter.upper()}",
            "status_tag": "LIVE",
            "rows": rows,
        }

    if template == "manim_flow":
        packets = [
            f"{t0} -> {t1}"[:20],
            f"proc: {t1}"[:20],
            f"out: {t2}"[:20],
        ]
        return {
            "header": f"{chapter.upper()} · DATA FLOW",
            "accent": "crimson" if beat_idx < total_beats * 0.5 else "cyan",
            "top_node": {"title": t0.upper()[:16], "sub": "Initiator / Input", "accent": "cyan"},
            "bottom_node": {"title": t2.upper()[:16], "sub": "Target / Runtime", "accent": "amber"},
            "side_node": {"title": t1.upper()[:16], "sub": "Active Layer", "accent": "crimson"},
            "log_title": "RUNTIME TRACE",
            "packets": packets,
        }

    if template == "manim_shield":
        return {
            "header": f"{chapter.upper()} · ISOLATION BOUNDARY",
            "accent": "emerald",
            "top_node": {"title": t0.upper()[:16], "sub": "Scoped Process", "accent": "cyan"},
            "bottom_node": {"title": t2.upper()[:16], "sub": "Shared Core", "accent": "emerald"},
            "side_node": {"title": "OUTSIDE HOP", "sub": "Isolated View", "accent": "crimson"},
            "blocked_label": "ISOLATED",
            "info_title": t1.upper()[:16],
            "info_line1": f"scope: {t0[:14]}",
            "info_line2": "BOUNDARY ENFORCED",
            "packets": [f"{t0[:10]}#1", f"{t1[:10]}#2", f"{t2[:10]}#3"],
        }

    if template == "manim_layers":
        layer_items = []
        if steps and len(steps) >= 3:
            for i, st in enumerate(steps[:5]):
                layer_items.append(
                    {
                        "key": f"LAYER 0{i + 1}",
                        "val": _short_title(st, 5),
                        "highlight": i == min(beat_idx % len(steps), 4),
                    }
                )
        else:
            layer_items = [
                {"key": "INTERFACE", "val": _short_title(idea, 4), "highlight": False},
                {"key": "CONTROL", "val": f"{t0} orchestration", "highlight": False},
                {"key": "CORE ENGINE", "val": f"{t1} & {t2} isolation", "highlight": True},
                {"key": "STORAGE / IO", "val": f"{t3} backing layer", "highlight": False},
                {"key": "HOST KERNEL", "val": "Shared OS Syscalls", "highlight": False},
            ]
        return {
            "header": f"{chapter.upper()} · STACK ANATOMY",
            "subtitle": f"{_short_title(idea, 4).upper()} · INTERNAL LAYERS",
            "accent": "cyan",
            "rows": layer_items[:5],
            "footer": _short_title(beat_text, 8).upper(),
        }

    if template == "manim_tree":
        children = []
        labels = [t1, t2, t3, "Shared Core"]
        for i, lbl in enumerate(labels[:4]):
            children.append(
                {
                    "title": str(lbl)[:16],
                    "sub": f"Node #{i + 1}",
                    "active": i == 1,
                }
            )
        return {
            "header": f"{chapter.upper()} · TOPOLOGY",
            "root_title": t0.upper()[:18],
            "root_sub": "Shared Root / Dispatcher",
            "connector_label": f"ROUTES VIA {t1.upper()[:14]}",
            "children": children,
        }

    if template == "manim_transform":
        return {
            "header": f"{chapter.upper()} · ARCHITECTURE UPGRADE",
            "accent": "emerald",
            "left_node": {"title": "CLIENT / APP", "sub": t0[:16], "accent": "cyan"},
            "right_node": {"title": "RUNTIME", "sub": t1[:16], "accent": "emerald"},
            "bottom_node": {"title": "OVERHEAD", "sub": "ELIMINATED", "accent": "crimson"},
            "before_label": f"LEGACY: {t2[:14]}",
            "after_label": f"UPGRADED: {t1[:14]}",
            "badge_text": f"{t0.upper()[:12]} -> OPTIMIZED",
        }

    if template == "code_diff":
        return {
            "title": chapter.upper()[:28],
            "badge": "MECHANISM DIFF",
            "rows": [
                {
                    "label": t0.upper()[:18],
                    "before": f"Naive assumption: heavy {t0} overhead",
                    "after": f"Actual: lightweight {t0} primitive",
                    "tag": "VERIFIED",
                },
                {
                    "label": t1.upper()[:18],
                    "before": f"Unconstrained {t1} access",
                    "after": f"Scoped & enforced {t1} boundary",
                    "tag": "ENFORCED",
                },
                {
                    "label": t2.upper()[:18],
                    "before": f"Full duplication per instance",
                    "after": f"Shared {t2} with zero-copy speed",
                    "tag": "OPTIMIZED",
                },
            ],
        }

    if template == "split_contrast":
        return {
            "top_label": "WHAT IT LOOKS LIKE ON THE SURFACE",
            "top_title": _short_title(idea, 4).upper(),
            "divider_text": "WHAT ACTUALLY HAPPENS",
            "bottom_label": chapter.upper(),
            "bottom_title": f"{t0.upper()} + {t1.upper()}",
            "pills": [f"1. {t0}", f"2. {t1}"],
        }

    if template == "inspector":
        return {
            "window_title": f"Inspector · {slugify(idea, 28)}",
            "spec_badge": "KERNEL / WIRE",
            "tree": [
                f"▼ Root Context ({_short_title(idea, 4)})",
                f"▼ Subsystem: {t0}",
                f"▼ Active Primitive: {t1}",
            ],
            "highlight_label": f"{t0}: {t1} -> {t2}",
            "highlight_tag": "ACTIVE",
            "raw_title": "STRUCTURED STATE SNAPSHOT",
            "raw_lines": [
                {"prefix": "0010  scope=", "match": t0, "suffix": "  mode=isolated"},
                {"prefix": "0020  limit=", "match": t1, "suffix": "  enforced=true"},
                {"prefix": "0030  layer=", "match": t2, "suffix": "  zero_copy=1"},
            ],
            "footer": _short_title(beat_text, 9).upper(),
        }

    if template == "terminal":
        cmd, lines = _extract_cli_command(beat_text, idea)
        return {
            "title": f"zsh — {slugify(idea, 20)}",
            "command": cmd,
            "output_lines": [
                {"text": ln, "highlight": idx >= len(lines) - 2} for idx, ln in enumerate(lines)
            ],
            "verified_banner": f"VERIFIED: {_short_title(chapter, 4).upper()}",
        }

    if template == "steps_roadmap":
        step_cards = []
        src = steps[:3] if len(steps) >= 2 else [
            f"Isolate with {t0}",
            f"Constrain resources via {t1}",
            f"Layer & verify with {t2}",
        ]
        accents = ["emerald", "violet", "cyan"]
        for i, st in enumerate(src[:3]):
            step_cards.append(
                {
                    "num": f"0{i + 1}",
                    "title": _short_title(st, 5),
                    "sub": st if len(st) <= 58 else st[:55] + "...",
                    "accent": accents[i % len(accents)],
                }
            )
        return {
            "eyebrow": "CORE ARCHITECTURE BREAKDOWN",
            "title": f"{len(step_cards)} KEY PILLARS",
            "steps": step_cards,
        }

    # cta_card
    clean_idea = _short_title(idea, 5, 38)
    clean_series = _clip_phrase(series.split(":")[0], 26).upper()
    return {
        "eyebrow": "COMPANION DEVELOPER LAB",
        "title": f"{clean_idea} — Lab & Cheat Sheet",
        "bullets": [
            f"Hands-on runnable repo & scripts for {_short_title(idea, 3, 24)}",
            "Annotated architecture diagrams & production checklist",
            f"Series Playlist: {series}",
        ],
        "playlist_label": f"{clean_series} PLAYLIST",
        "cta_tag": "FREE REPO ->",
        "loop_text": "↻ KEEP BUILDING — NEXT EPISODE",
    }


def _try_llm_storyboard(
    idea: str,
    steps: list[str],
    transcript: str,
    fmt: str,
    series: str,
) -> dict[str, Any] | None:
    """Optionally call Gemini or OpenAI when API keys are set to author bespoke scripts & visual_data."""
    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    if not gemini_key and not openai_key:
        return None

    system_prompt = (
        "You are an elite Software Architect & Motion Graphics Director. "
        "Output ONLY valid JSON matching the exact schema requested. No markdown fences."
    )
    target_beats = "12 to 16 atomic beats (200-225 words total, targeting 65-85 seconds)" if fmt == "short" else "18 to 30 chaptered beats"
    user_prompt = f"""Create a complete educational software video storyboard JSON for:
IDEA: {idea}
FORMAT: {fmt} ({target_beats})
SERIES: {series}
OPTIONAL USER STEPS (follow strictly if provided): {json.dumps(steps)}
OPTIONAL USER TRANSCRIPT (preserve narration faithfully if provided; split into atomic visual beats): {transcript or 'None - write a sharp, first-principles script with zero greetings and a pattern-interrupt hook.'}

Allowed visual_template values: {json.dumps(UNIVERSAL_TEMPLATES)}
Allowed arc values: ["hook", "agitation", "mechanism", "payoff", "cta_loop"]
Allowed sfx values: ["impact_hit", "whoosh_fast", "whoosh_soft", "alert_glitch", "lock_click", "scan_ping", "typing_burst", "success_chime", "loop_riser"]
Allowed camera_motion values: ["punch_in", "zoom_in", "zoom_out", "pan_right", "hold_float"]

Include at least 3 Manim templates (manim_flow, manim_shield, manim_layers, manim_tree, manim_transform) and a terminal proof beat.
Return JSON with keys:
- title (string)
- technical_citations (list of 3-5 real docs/RFCs/specs)
- thumbnail: {{badge, headline_lines (3 short uppercase strings), accent_line_index (0-2), subheadline, top_card_text, bottom_card_title, bottom_card_line1, bottom_card_line2}}
- beats: list of {{id, arc, chapter, tts_text, caption_text, pause_after_sec, visual_template, sfx, camera_motion, highlight_terms, visual_data}}
"""

    try:
        if gemini_key:
            model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gemini_key}"
            resp = requests.post(
                url,
                json={
                    "contents": [{"parts": [{"text": f"{system_prompt}\n\n{user_prompt}"}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
                },
                timeout=90,
            )
            resp.raise_for_status()
            txt = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(txt)

        if openai_key:
            model = os.getenv("OPENAI_LLM_MODEL", "gpt-4o-mini")
            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.4,
                },
                timeout=90,
            )
            resp.raise_for_status()
            txt = resp.json()["choices"][0]["message"]["content"]
            return json.loads(txt)
    except Exception as exc:
        print(f"[PLANNER] LLM director unavailable ({exc}); falling back to offline heuristic compiler.")
    return None


def _build_offline_beats(
    idea: str,
    steps: list[str],
    transcript: str,
    loop_ending: bool = True,
) -> list[dict[str, str]]:
    """Build atomic beat narration & chapter list from user transcript, steps, or idea alone."""
    if transcript:
        chunks = _split_transcript_into_beats(transcript)
        out: list[dict[str, str]] = []
        for idx, ch in enumerate(chunks):
            if idx == 0:
                chapter = "The Hook"
            elif idx == len(chunks) - 1:
                chapter = "Takeaway & Next Step"
            elif steps:
                s_idx = min(len(steps) - 1, int((idx - 1) / max(len(chunks) - 2, 1) * len(steps)))
                chapter = _short_title(steps[s_idx], 4)
            else:
                chapter = _short_title(ch, 4)
            out.append({"chapter": chapter, "text": ch})
        return out

    # No transcript supplied -> expand from user steps (or synthesize from idea)
    if not steps:
        steps = [
            f"The common misconception around {idea}",
            f"How {idea} actually operates under the hood",
            f"The core architecture layers powering {idea}",
            f"The main performance or security bottleneck to watch",
            f"How to verify and optimize {idea} in production",
        ]

    beats: list[dict[str, str]] = [
        {
            "chapter": "The Misconception",
            "text": f"Most developers misunderstand {idea}. Here is what is actually happening under the hood.",
        }
    ]
    for idx, step in enumerate(steps):
        ch = _short_title(step, 4)
        clean_step = step.rstrip(".")
        if idx == 0:
            beats.append(
                {
                    "chapter": ch,
                    "text": f"First, look closely at the core mechanism: {clean_step}.",
                }
            )
        elif idx == len(steps) - 1:
            beats.append(
                {
                    "chapter": ch,
                    "text": f"Finally, you can verify this behavior yourself: {clean_step}.",
                }
            )
        else:
            beats.append(
                {
                    "chapter": ch,
                    "text": f"Step {idx + 1}: {clean_step}. This single design choice explains why modern systems scale cleanly.",
                }
            )
    closing_line = (
        f"Grab the free lab and cheat sheet for {idea} in our playlist — because even today..."
        if loop_ending
        else f"Grab the free lab and cheat sheet for {idea} in our playlist, and subscribe for the next breakdown."
    )
    beats.append(
        {
            "chapter": "Full Lab & Playlist",
            "text": closing_line,
        }
    )
    return beats


def _choose_template_sequence(num_beats: int, beat_texts: list[str]) -> list[str]:
    """Select a high-retention visual template sequence balancing Manim vector & Remotion UI scenes."""
    if num_beats <= 1:
        return ["title_hook"]
    if num_beats == 2:
        return ["title_hook", "cta_card"]

    # Rich curated rotation for middle beats (ensuring Manim + Remotion variety every 2-4s)
    middle_cycle = [
        "live_feed",
        "manim_flow",
        "manim_shield",
        "code_diff",
        "split_contrast",
        "manim_layers",
        "inspector",
        "manim_tree",
        "steps_roadmap",
        "manim_transform",
        "code_diff",
        "terminal",
    ]
    chosen: list[str] = ["title_hook"]
    for i in range(1, num_beats - 1):
        txt = beat_texts[i].lower()
        # Context-aware override when a beat mentions terminal/command/verify/inspect/layers
        if i == num_beats - 2 and any(k in txt for k in ("verify", "curl", "docker", "run", "command", "inspect", "explain", "terminal", "cli", "test")):
            chosen.append("terminal")
        elif any(k in txt for k in ("layer", "union", "overlay", "stack", "packet", "header", "frame")) and "manim_layers" not in chosen[-2:]:
            chosen.append("manim_layers")
        elif any(k in txt for k in ("isolate", "sandbox", "cgroup", "namespace", "encrypt", "tunnel", "lock", "shield")) and "manim_shield" not in chosen[-2:]:
            chosen.append("manim_shield")
        elif any(k in txt for k in ("tree", "branch", "shard", "multi", "cdn", "cluster", "fan", "node")) and "manim_tree" not in chosen[-2:]:
            chosen.append("manim_tree")
        elif any(k in txt for k in ("upgrade", "replace", "instead", "transform", "migrate", "fix")) and "manim_transform" not in chosen[-2:]:
            chosen.append("manim_transform")
        else:
            chosen.append(middle_cycle[(i - 1) % len(middle_cycle)])
    chosen.append("cta_card")
    return chosen


def build_storyboard(
    idea: str,
    steps_raw: str | list[str] | None = None,
    transcript_raw: str | None = None,
    fmt: str = "short",
    series: str = "Software Architecture: Novice to Architect",
    episode_slug: str | None = None,
    loop_ending: bool = True,
    custom_thumbnail: dict[str, Any] | None = None,
    custom_tags: list[str] | None = None,
    custom_hashtags: list[str] | None = None,
    custom_citations: list[str] | None = None,
) -> dict[str, Any]:
    """Compile user inputs into a complete universal script.json ready for end-to-end rendering."""
    steps = parse_steps_input(steps_raw)
    transcript = load_text_or_file(transcript_raw)
    ep_id = episode_slug or slugify(idea)
    is_short = fmt.lower().startswith("short")
    resolution = [1080, 1920] if is_short else [1920, 1080]
    format_tag = "short_9x16" if is_short else "long_16x9"

    llm_plan = _try_llm_storyboard(idea, steps, transcript, "short" if is_short else "long", series)
    if llm_plan and isinstance(llm_plan.get("beats"), list) and len(llm_plan["beats"]) >= 4:
        print(f"[PLANNER] Built LLM-directed storyboard ({len(llm_plan['beats'])} beats)")
        beats_out = []
        for idx, b in enumerate(llm_plan["beats"]):
            vt = b.get("visual_template", "title_hook")
            if vt not in UNIVERSAL_TEMPLATES:
                vt = "manim_flow" if "manim" in vt else "code_diff"
            beats_out.append(
                {
                    "id": b.get("id") or f"b{idx + 1:02d}_{slugify(b.get('chapter', 'beat'), 18)}",
                    "arc": b.get("arc", "mechanism"),
                    "chapter": b.get("chapter", f"Part {idx + 1}"),
                    "tts_text": b.get("tts_text") or _tts_friendly(b.get("caption_text", "")),
                    "caption_text": b.get("caption_text") or b.get("tts_text", ""),
                    "pause_after_sec": float(b.get("pause_after_sec", 0.16)),
                    "visual_scene": f"b{idx + 1:02d}_{vt}" if vt.startswith("manim_") else vt,
                    "visual_template": vt,
                    "sfx": b.get("sfx", "whoosh_fast"),
                    "camera_motion": b.get("camera_motion", "zoom_in"),
                    "highlight_terms": b.get("highlight_terms") or _extract_tech_terms(b.get("caption_text", "")),
                    "visual_data": b.get("visual_data") or _build_visual_data(
                        vt, idea, b.get("caption_text", ""), b.get("chapter", ""),
                        _extract_tech_terms(b.get("caption_text", "")), steps, idx, len(llm_plan["beats"]), series
                    ),
                }
            )
        return {
            "episode_id": ep_id,
            "idea": idea,
            "title": llm_plan.get("title") or idea,
            "series": series,
            "playlist_level": "Novice -> Intermediate -> Architect",
            "format": format_tag,
            "target_fps": 60,
            "resolution": resolution,
            "target_duration_range_sec": [61, 90] if is_short else [300, 3600],
            "technical_citations": llm_plan.get("technical_citations") or [f"Primary documentation & architecture specs for {idea}"],
            "thumbnail": llm_plan.get("thumbnail") or _default_thumbnail(idea, steps),
            "beats": beats_out,
        }

    # Offline Deterministic Storyboard Compiler (Zero API Keys Required)
    raw_beats = _build_offline_beats(idea, steps, transcript, loop_ending=(loop_ending and is_short))
    templates = _choose_template_sequence(len(raw_beats), [b["text"] for b in raw_beats])
    n = len(raw_beats)

    sfx_by_template = {
        "title_hook": "impact_hit",
        "live_feed": "whoosh_fast",
        "manim_flow": "alert_glitch",
        "manim_shield": "lock_click",
        "manim_layers": "scan_ping",
        "manim_tree": "whoosh_soft",
        "manim_transform": "success_chime",
        "code_diff": "scan_ping",
        "split_contrast": "impact_hit",
        "inspector": "scan_ping",
        "terminal": "typing_burst",
        "steps_roadmap": "success_chime",
        "cta_card": "loop_riser",
    }
    cam_cycle = ["punch_in", "zoom_in", "pan_right", "zoom_out"]

    beats_out = []
    for idx, (rb, vt) in enumerate(zip(raw_beats, templates)):
        frac = idx / max(n - 1, 1)
        if idx == 0:
            arc = "hook"
        elif idx == n - 1:
            arc = "cta_loop"
        elif frac < 0.30:
            arc = "agitation"
        elif frac < 0.68:
            arc = "mechanism"
        else:
            arc = "payoff"

        caption_txt = rb["text"]
        terms = _extract_tech_terms(caption_txt)
        v_data = _build_visual_data(vt, idea, caption_txt, rb["chapter"], terms, steps, idx, n, series)

        beats_out.append(
            {
                "id": f"b{idx + 1:02d}_{slugify(rb['chapter'], 18)}",
                "arc": arc,
                "chapter": rb["chapter"],
                "tts_text": _tts_friendly(caption_txt),
                "caption_text": caption_txt,
                "pause_after_sec": 0.14 if idx < n - 1 else (0.14 if (loop_ending and is_short) else 0.65),
                "visual_scene": f"b{idx + 1:02d}_{vt}" if vt.startswith("manim_") else vt,
                "visual_template": vt,
                "sfx": sfx_by_template.get(vt, "whoosh_fast"),
                "camera_motion": "punch_in" if idx in (0, 1) else cam_cycle[idx % len(cam_cycle)],
                "highlight_terms": terms,
                "visual_data": v_data,
            }
        )

    print(f"[PLANNER] Compiled offline storyboard ({len(beats_out)} beats, {sum(len(b['caption_text'].split()) for b in beats_out)} words)")
    return {
        "episode_id": ep_id,
        "idea": idea,
        "title": idea,
        "series": series,
        "playlist_level": "Novice -> Intermediate -> Architect",
        "format": format_tag,
        "target_fps": 60,
        "resolution": resolution,
        "target_duration_range_sec": [61, 90] if is_short else [300, 3600],
        "technical_citations": custom_citations or _default_citations(idea),
        "thumbnail": custom_thumbnail or _default_thumbnail(idea, steps),
        "custom_tags": custom_tags or [],
        "custom_hashtags": custom_hashtags or [],
        "beats": beats_out,
    }


def _default_thumbnail(idea: str, steps: list[str]) -> dict[str, Any]:
    clean_idea = re.sub(r"\([^)]*\)", "", idea).strip()
    terms = _extract_tech_terms(clean_idea, max_terms=3)
    core_words = [w.strip("():,-") for w in clean_idea.split() if w.lower() not in ("how", "why", "what", "actually", "really", "works", "work", "explained")]
    line1 = (core_words[0] if len(core_words) > 0 else "SYSTEM").upper()[:12]
    line2 = (core_words[1] if len(core_words) > 1 else "DEEP DIVE").upper()[:12]
    line3 = "EXPLAINED." if "not" not in idea.lower() else "NO MYTHS."
    if len(core_words) >= 2 and "not" in idea.lower():
        m_not = re.search(r"not\s+([A-Za-z0-9 -]{2,16})", idea, flags=re.I)
        if m_not:
            not_target = m_not.group(1).strip(" )").split()[-1].upper()[:10]
            line1 = core_words[0].upper()[:12]
            line2 = f"NOT {not_target}!"
            line3 = "EXPLAINED."

    slug_clean = _clip_phrase(slugify(clean_idea, 36).replace("_", " "), 22).replace(" ", "-")
    return {
        "badge": f"{' · '.join(t.upper() for t in terms[:3]) or 'ARCHITECTURE DEEP DIVE'}",
        "headline_lines": [line1, line2, line3],
        "accent_line_index": 1,
        "subheadline": f"UNDER THE HOOD · {_short_title(clean_idea, 4, 28).upper()}",
        "top_card_text": f"sys://{slug_clean}",
        "bottom_card_title": "ARCHITECTURE PROOF",
        "bottom_card_line1": _short_title(steps[0], 5, 32) if len(steps) > 0 else f"Core: {terms[0] if terms else 'Kernel'}",
        "bottom_card_line2": _short_title(steps[1], 5, 30) if len(steps) > 1 else "LIVE VERIFICATION",
    }


def _default_citations(idea: str) -> list[str]:
    low = idea.lower()
    if "docker" in low or "container" in low:
        return [
            "Linux Kernel Documentation — Namespaces (pid_namespaces, net_namespaces, mount_namespaces)",
            "Linux Kernel Documentation — Control Groups v2 (cgroups-v2)",
            "OCI Runtime Specification — Open Container Initiative (opencontainers/runtime-spec)",
            "Linux Overlay Filesystem (OverlayFS) Kernel Specification",
        ]
    if "index" in low or "b-tree" in low or "sql" in low or "database" in low:
        return [
            "PostgreSQL Documentation — Index Types & B-Tree Internals",
            "Lehman & Yao (1981) — Efficient Locking for Concurrent Operations on B-Trees",
            "Use The Index, Luke — Anatomy of an SQL Index",
        ]
    return [
        f"Official technical specifications and engineering documentation for {idea}",
        "First-principles systems architecture walkthrough & live CLI verification",
    ]

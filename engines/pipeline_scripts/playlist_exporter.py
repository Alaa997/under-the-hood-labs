"""
Organize all ready-to-post Shorts (both Shorts v1 10-pack and new 20-episode studio)
into exact YouTube Playlist folders with 1-click POST_ME.html guides and SRT subtitles.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYLISTS_ROOT = REPO_ROOT / "YouTube_Playlists"
SHORTS_V1_ROOT = Path(r"C:\Users\Alaa\Desktop\YouTubeShorts")

# Canonical 5 YouTube Channel Playlists
SERIES_TO_PLAYLIST = {
    "Series 1: AI Agents & Protocols": "AI Agents and Protocols",
    "Series 2: Cybersecurity & Hidden Internet Mechanics": "Cybersecurity and Networking",
    "Series 3: Programming Language & Architecture Wars": "Programming Languages and Architecture",
    "Series 4: System Design & Interview Essentials": "System Design Cloud and DevOps",
    "Series 5: Web & Frontend Internals": "APIs and Web Architecture",
}

# Mapping of the 10 Shorts v1 folders -> (YouTube Playlist Name, Clean Episode Folder Name)
SHORTS_V1_MAP: list[tuple[str, str, str]] = [
    ("01_HTTPS_TLS_SNI", "Cybersecurity and Networking", "01_HTTPS_TLS_and_What_Your_ISP_Sees"),
    ("03_DNS_Lookup", "Cybersecurity and Networking", "02_How_DNS_Lookup_Actually_Works"),
    ("04_TCP_UDP_QUIC", "Cybersecurity and Networking", "03_TCP_vs_UDP_vs_QUIC_HTTP3"),
    ("07_JWT_vs_Sessions", "Cybersecurity and Networking", "04_JWT_vs_Session_Cookies_Auth"),
    ("02_Docker_Containers", "System Design Cloud and DevOps", "01_How_Docker_Containers_Work"),
    ("05_Reverse_Proxy_LB", "System Design Cloud and DevOps", "02_Reverse_Proxy_vs_Load_Balancer"),
    ("06_Kubernetes", "System Design Cloud and DevOps", "03_How_Kubernetes_Works"),
    ("09_Redis_Caching", "System Design Cloud and DevOps", "04_How_Redis_Caching_Works"),
    ("10_SQL_BTree_Indexes", "System Design Cloud and DevOps", "05_SQL_Database_BTree_Indexes"),
    ("08_REST_Graphql_GRPC", "APIs and Web Architecture", "01_REST_vs_GraphQL_vs_gRPC"),
]


def _fmt_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_srt_from_timestamps(timestamps_path: Path, out_srt: Path, words_per_cue: int = 5) -> None:
    data = json.loads(timestamps_path.read_text(encoding="utf-8"))
    words = data.get("words", [])
    lines: list[str] = []
    idx = 1
    for i in range(0, len(words), words_per_cue):
        chunk = words[i : i + words_per_cue]
        if not chunk:
            continue
        start = float(chunk[0]["start"])
        end = float(chunk[-1]["end"])
        text = " ".join(str(w["word"]) for w in chunk)
        lines.append(f"{idx}\n{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}\n{text}\n")
        idx += 1
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def inject_playlist_into_post_me(html_text: str, playlist_name: str, folder_name: str) -> str:
    """Update header folder label and inject 1-click Copy YouTube Playlist box into existing POST_ME.html."""
    escaped_pl = html.escape(playlist_name)
    escaped_folder = html.escape(folder_name)

    # Update READY TO POST header line
    html_text = re.sub(
        r"READY TO POST &middot; FOLDER: [^<]+",
        f"YOUTUBE PLAYLIST: {escaped_pl} &middot; FOLDER: {escaped_folder}",
        html_text,
    )
    html_text = re.sub(
        r"<title>[^<]+</title>",
        f"<title>Post Pack — [{escaped_pl}] {escaped_folder}</title>",
        html_text,
    )

    playlist_field = f"""        <div class="field">
          <div class="field-head">
            <span class="field-label">0. YouTube Playlist (Add to this exact Playlist!)</span>
            <button class="copy-btn" onclick="copyById('yt-playlist', this)">Copy Playlist</button>
          </div>
          <div class="copy-box" id="yt-playlist" style="font-weight:800; color:#5f7f4e;">{escaped_pl}</div>
        </div>

"""
    if 'id="yt-playlist"' not in html_text:
        target = '<h2>YouTube Shorts <span class="tag-yt">1-Click Copy</span></h2>'
        if target in html_text:
            html_text = html_text.replace(target, target + "\n\n" + playlist_field, 1)
    return html_text


def render_post_me_html_for_studio_episode(
    episode_id: str,
    playlist_name: str,
    folder_name: str,
    duration_sec: float,
    meta: dict[str, Any],
) -> str:
    yt = meta["youtube_shorts"]
    tt = meta["tiktok"]
    title = html.escape(yt["title"])
    desc = html.escape(yt["description"])
    tags = html.escape(", ".join(yt["tags"]))
    pin = html.escape(meta.get("pinned_comment", ""))
    tt_cap = html.escape(tt["caption"])
    pl = html.escape(playlist_name)
    fld = html.escape(folder_name)

    return f"""<!DOCTYPE html>
<html lang="en" data-episode-id="{html.escape(episode_id)}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Post Pack — [{pl}] {fld}</title>
  <style>
    :root {{
      --bg: #e9dccb; --card: #f6ede0; --card2: #eadbc8; --border: #d2bfa6;
      --text: #3b2f26; --muted: #85715f; --cyan: #a1583a; --emerald: #5f7f4e;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: var(--bg); color: var(--text); padding: 24px 18px 60px; line-height: 1.5; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }}
    .hero {{ background: linear-gradient(135deg, #f8f0e4, #ecd9c2); border: 1px solid var(--border); border-radius: 18px; padding: 22px; display: grid; grid-template-columns: 1fr 220px; gap: 20px; align-items: center; }}
    @media (max-width: 760px) {{ .hero {{ grid-template-columns: 1fr; }} }}
    h1 {{ margin: 0 0 8px; font-size: 24px; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .badge {{ font-size: 12px; font-weight: 700; padding: 5px 11px; border-radius: 999px; border: 1px solid #a9c294; background: #dfead3; color: #3f5a32; }}
    .thumb {{ width: 100%; border-radius: 12px; border: 1px solid var(--border); display: block; }}
    .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
    @media (max-width: 860px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 20px; }}
    .card h2 {{ margin: 0 0 14px; font-size: 18px; display: flex; align-items: center; justify-content: space-between; }}
    .field {{ margin-bottom: 14px; }}
    .field-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
    .field-label {{ font-size: 13px; font-weight: 700; color: #5a4636; }}
    .copy-box {{ background: #fbf5ea; border: 1px solid var(--border); border-radius: 10px; padding: 12px; font-size: 13.5px; white-space: pre-wrap; word-break: break-word; color: #3b2f26; max-height: 220px; overflow-y: auto; }}
    .copy-btn {{ background: #a1583a; color: #fffaf3; border: none; border-radius: 8px; padding: 6px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer; }}
    .copy-btn.copied {{ background: #5f7f4e; }}
    .btn-outline {{ background: var(--card2); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 14px; font-size: 13px; font-weight: 700; cursor: pointer; margin-top: 12px; }}
    .time-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    .time-card {{ background: #fbf5ea; border: 1px solid var(--border); border-radius: 12px; padding: 14px; font-size: 13.5px; }}
    .time-card strong {{ color: var(--cyan); display: block; margin-bottom: 4px; }}
    video.preview {{ width: 100%; max-height: 440px; border-radius: 12px; background: #000; margin-top: 10px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <div>
        <div style="font-size:12px; color:var(--cyan); font-weight:800; letter-spacing:0.08em;">YOUTUBE PLAYLIST: {pl} &middot; FOLDER: {fld}</div>
        <h1>{title}</h1>
        <div class="badges">
          <span class="badge">Playlist: {pl}</span>
          <span class="badge">Video: video.mp4 ({duration_sec:.1f}s)</span>
          <span class="badge">Cover: cover.png + cover_16x9.png</span>
          <span class="badge">Subtitles: subtitles.srt</span>
          <span class="badge">TikTok &gt;60s Rewards: YES</span>
        </div>
        <button class="btn-outline" onclick="var b=document.getElementById('pbox'); b.style.display=b.style.display==='none'?'block':'none';">Preview Video Here</button>
      </div>
      <img class="thumb" src="cover.png" alt="Cover" />
    </section>

    <div id="pbox" class="card" style="display:none;">
      <h2>Video Preview</h2>
      <video class="preview" controls src="video.mp4"></video>
    </div>

    <section class="card">
      <h2>Best Time to Post (Netherlands Time) <span id="nlClock" style="font-size:14px; color:var(--emerald);"></span></h2>
      <div class="time-grid">
        <div class="time-card">
          <strong>YouTube Shorts (NL Time)</strong>
          Best days: <b>Tuesday – Thursday</b><br/>Peak time: <b>18:00 – 20:30 NL</b><br/>Weekend peak: <b>15:00 – 17:30 NL</b>
        </div>
        <div class="time-card">
          <strong>TikTok (NL Time)</strong>
          Best days: <b>Tuesday – Thursday &amp; Sunday</b><br/>Peak time: <b>19:00 – 21:30 NL</b><br/>Weekend peak: <b>16:00 – 18:30 NL</b>
        </div>
      </div>
    </section>

    <div class="grid2">
      <section class="card">
        <h2>YouTube Shorts <span style="font-size:13px; color:#b4443c;">1-Click Copy</span></h2>
        <div class="field">
          <div class="field-head"><span class="field-label">0. YouTube Playlist (Add to this exact Playlist!)</span><button class="copy-btn" onclick="copyById('yt-playlist', this)">Copy Playlist</button></div>
          <div class="copy-box" id="yt-playlist" style="font-weight:800; color:#5f7f4e;">{pl}</div>
        </div>
        <div class="field">
          <div class="field-head"><span class="field-label">1. Title</span><button class="copy-btn" onclick="copyById('yt-title', this)">Copy Title</button></div>
          <div class="copy-box" id="yt-title">{title}</div>
        </div>
        <div class="field">
          <div class="field-head"><span class="field-label">2. Description</span><button class="copy-btn" onclick="copyById('yt-desc', this)">Copy Description</button></div>
          <div class="copy-box" id="yt-desc">{desc}</div>
        </div>
        <div class="field">
          <div class="field-head"><span class="field-label">3. Tags</span><button class="copy-btn" onclick="copyById('yt-tags', this)">Copy Tags</button></div>
          <div class="copy-box" id="yt-tags">{tags}</div>
        </div>
        <div class="field" style="margin-bottom:0;">
          <div class="field-head"><span class="field-label">4. First Comment to Pin</span><button class="copy-btn" onclick="copyById('yt-pin', this)">Copy Comment</button></div>
          <div class="copy-box" id="yt-pin">{pin}</div>
        </div>
      </section>

      <section class="card">
        <h2>TikTok (&gt;60s Creator Rewards) <span style="font-size:13px; color:var(--cyan);">1-Click Copy</span></h2>
        <div class="field">
          <div class="field-head"><span class="field-label">1. TikTok Caption + Hashtags</span><button class="copy-btn" onclick="copyById('tt-cap', this)">Copy Caption</button></div>
          <div class="copy-box" id="tt-cap">{tt_cap}</div>
        </div>
        <div class="field" style="margin-bottom:0;">
          <div class="field-head"><span class="field-label">2. Pinned Comment</span><button class="copy-btn" onclick="copyById('tt-pin', this)">Copy Comment</button></div>
          <div class="copy-box" id="tt-pin">{pin}</div>
        </div>
      </section>
    </div>
  </div>
  <script>
    function copyById(id, btn) {{
      const txt = document.getElementById(id).innerText;
      navigator.clipboard.writeText(txt).then(() => {{
        const old = btn.innerText; btn.innerText = 'Copied!'; btn.classList.add('copied');
        setTimeout(() => {{ btn.innerText = old; btn.classList.remove('copied'); }}, 1600);
      }});
    }}
    function tickNL() {{
      const now = new Date().toLocaleTimeString('nl-NL', {{ timeZone: 'Europe/Amsterdam', hour: '2-digit', minute: '2-digit' }});
      const el = document.getElementById('nlClock'); if (el) el.innerText = 'Now in NL: ' + now;
    }}
    tickNL(); setInterval(tickNL, 15000);
  </script>
</body>
</html>
"""


def export_studio_episode(episode_id: str, src_ep_dir: Path, folder_name: str) -> Path:
    meta = json.loads((src_ep_dir / "metadata.json").read_text(encoding="utf-8"))
    ts = json.loads((src_ep_dir / "timestamps.json").read_text(encoding="utf-8"))
    series = meta.get("series", "Series 1: AI Agents & Protocols")
    playlist_name = SERIES_TO_PLAYLIST.get(series, "AI Agents and Protocols")

    dest = PLAYLISTS_ROOT / playlist_name / folder_name
    dest.mkdir(parents=True, exist_ok=True)

    shutil.copy2(src_ep_dir / "final_9x16.mp4", dest / "video.mp4")
    shutil.copy2(src_ep_dir / "thumbnail.png", dest / "cover.png")
    if (src_ep_dir / "thumbnail_16x9.png").exists():
        shutil.copy2(src_ep_dir / "thumbnail_16x9.png", dest / "cover_16x9.png")

    build_srt_from_timestamps(src_ep_dir / "timestamps.json", dest / "subtitles.srt")
    post_html = render_post_me_html_for_studio_episode(
        episode_id=episode_id,
        playlist_name=playlist_name,
        folder_name=folder_name,
        duration_sec=float(ts["duration_sec"]),
        meta=meta,
    )
    (dest / "POST_ME.html").write_text(post_html, encoding="utf-8")

    if (src_ep_dir / "lead_magnet").exists():
        if (dest / "lead_magnet").exists():
            shutil.rmtree(dest / "lead_magnet")
        shutil.copytree(src_ep_dir / "lead_magnet", dest / "lead_magnet")

    return dest


def import_shorts_v1_playlists_and_studio() -> list[tuple[str, str]]:
    imported: list[tuple[str, str]] = []
    if not SHORTS_V1_ROOT.exists():
        return imported

    # 1. Import all 10 ready-to-post videos into YouTube_Playlists/<Playlist Name>/
    for src_folder, playlist_name, clean_folder in SHORTS_V1_MAP:
        src_dir = SHORTS_V1_ROOT / "output" / src_folder
        if not src_dir.exists():
            continue
        dest_dir = PLAYLISTS_ROOT / playlist_name / clean_folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        for item in src_dir.iterdir():
            if item.is_file():
                if item.name == "POST_ME.html":
                    raw_html = item.read_text(encoding="utf-8")
                    patched = inject_playlist_into_post_me(raw_html, playlist_name, clean_folder)
                    (dest_dir / "POST_ME.html").write_text(patched, encoding="utf-8")
                else:
                    shutil.copy2(item, dest_dir / item.name)
        imported.append((playlist_name, clean_folder))

    # 2. Ensure all 5 playlist directories exist (including Programming Languages placeholder)
    for pl_name in SERIES_TO_PLAYLIST.values():
        pl_dir = PLAYLISTS_ROOT / pl_name
        pl_dir.mkdir(parents=True, exist_ok=True)
        if not any(pl_dir.iterdir()):
            (pl_dir / "README.md").write_text(
                f"# YouTube Playlist: {pl_name}\n\nUpcoming episodes in this series (TypeScript vs Python, Rust Memory Safety, Python AI Glue, Deleting Microservices) will automatically export here.\n",
                encoding="utf-8",
            )

    # 3. Archive Shorts v1 clean source code & scripts into shorts_v1_studio/ (no heavy temp caches/venv/duplicate MP4s)
    v1_dest = REPO_ROOT / "shorts_v1_studio"
    v1_dest.mkdir(parents=True, exist_ok=True)
    for top_file in (".env.example", "eduvid.ps1", "generate.py", "README.md", "requirements.txt", "START_TOOL.bat", "STOP_TOOL.bat"):
        sf = SHORTS_V1_ROOT / top_file
        if sf.exists():
            shutil.copy2(sf, v1_dest / top_file)

    for code_dir in ("engine", "studio", "examples"):
        sd = SHORTS_V1_ROOT / code_dir
        if sd.exists():
            dd = v1_dest / code_dir
            if dd.exists():
                shutil.rmtree(dd)
            shutil.copytree(sd, dd, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".server.pid", "_active_brief.json"))

    rem_src = SHORTS_V1_ROOT / "remotion"
    if rem_src.exists():
        rem_dst = v1_dest / "remotion"
        if rem_dst.exists():
            shutil.rmtree(rem_dst)
        shutil.copytree(rem_src, rem_dst, ignore=shutil.ignore_patterns("node_modules", "out", ".remotion", "episode"))

    eps_src = SHORTS_V1_ROOT / "episodes"
    if eps_src.exists():
        for ep_folder in sorted(eps_src.iterdir()):
            if not ep_folder.is_dir():
                continue
            ep_dst = v1_dest / "episodes" / ep_folder.name
            ep_dst.mkdir(parents=True, exist_ok=True)
            for f in ep_folder.iterdir():
                if f.is_file() and f.suffix in (".json", ".srt", ".vtt", ".py", ".md"):
                    shutil.copy2(f, ep_dst / f.name)
            manim_sub = ep_folder / "manim"
            if manim_sub.exists():
                m_dst = ep_dst / "manim"
                m_dst.mkdir(parents=True, exist_ok=True)
                for mf in manim_sub.glob("*.py"):
                    shutil.copy2(mf, m_dst / mf.name)

    return imported


def write_master_playlists_readme() -> None:
    lines = [
        "# YouTube Playlists — Ready to Post",
        "",
        "Every folder below has the **exact name of its YouTube Playlist**.",
        "When posting to YouTube Shorts or TikTok:",
        "1. Open the playlist folder below.",
        "2. Open the episode folder inside it and double-click **`POST_ME.html`**.",
        "3. Upload **`video.mp4`** + **`cover.png`**, copy-paste Title/Description/Tags with 1 click, and select the matching **YouTube Playlist name**!",
        "",
    ]
    for pl_name in SERIES_TO_PLAYLIST.values():
        pl_dir = PLAYLISTS_ROOT / pl_name
        lines.append(f"## Playlist: `{pl_name}`")
        subdirs = sorted([d for d in pl_dir.iterdir() if d.is_dir()]) if pl_dir.exists() else []
        if subdirs:
            for d in subdirs:
                lines.append(f"- `{d.name}/` (`video.mp4`, `cover.png`, `POST_ME.html`, `subtitles.srt`)")
        else:
            lines.append("- *(Upcoming episodes in Batch 1–3 will appear here automatically)*")
        lines.append("")
    (PLAYLISTS_ROOT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    PLAYLISTS_ROOT.mkdir(parents=True, exist_ok=True)
    imported = import_shorts_v1_playlists_and_studio()
    ep01_dest = export_studio_episode("EP-01", REPO_ROOT / "episodes" / "EP-01_mcp-vs-apis", "01_MCP_vs_Traditional_APIs")
    write_master_playlists_readme()
    print(f"Imported {len(imported)} Shorts v1 episodes + exported EP-01 -> {ep01_dest}")


if __name__ == "__main__":
    main()

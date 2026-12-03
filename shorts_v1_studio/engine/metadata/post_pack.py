"""Clean Post-Ready Output Exporter & One-Click POST_ME.html Generator.

Exports ONLY the files needed to upload into a short, readable folder under `output/`:
  output/<NN_Short_Name>/
    - video.mp4
    - cover.png
    - subtitles.srt
    - POST_ME.html   (1-click copy pack for TikTok & YouTube Shorts + NL posting times + checklist)
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from typing import Any

FILLER_WORDS = {
    "how", "why", "what", "the", "a", "an", "actually", "really", "work", "works",
    "explained", "not", "vs", "and", "or", "in", "of", "to", "for", "your", "you",
    "do", "does", "dont", "doesn", "doesnt", "hide", "websites", "visit", "lightweight",
    "ep01", "ep02", "ep03", "ep04", "ep05", "ep06", "ep07", "ep08", "ep09",
}


def make_short_folder_name(out_root: Path, idea: str, episode_id: str) -> str:
    """Create a short, clean, human-friendly folder name like '01_HTTPS_Myths'."""
    out_root.mkdir(parents=True, exist_ok=True)

    # Check if this episode was already exported into an existing output subfolder
    for sub in sorted(out_root.iterdir()):
        if not sub.is_dir():
            continue
        marker = sub / "POST_ME.html"
        if marker.exists():
            txt = marker.read_text(encoding="utf-8", errors="ignore")
            if f'data-episode-id="{episode_id}"' in txt:
                return sub.name

    # Pick next sequential 2-digit prefix
    used_nums: list[int] = []
    for sub in out_root.iterdir():
        if sub.is_dir():
            m = re.match(r"^(\d{2})_", sub.name)
            if m:
                used_nums.append(int(m.group(1)))
    next_num = (max(used_nums) + 1) if used_nums else 1

    # Extract 2-3 clean short words from idea (or fallback to episode_id)
    cleaned = re.sub(r"['’]", "", idea or episode_id)
    cleaned_main = re.sub(r"\([^)]*\)", "", cleaned)
    words = [w for w in re.findall(r"[A-Za-z0-9]+", cleaned_main) if len(w) >= 2 and w.lower() not in FILLER_WORDS]
    if len(words) < 2:
        words = [w for w in re.findall(r"[A-Za-z0-9]+", cleaned) if len(w) >= 2 and w.lower() not in FILLER_WORDS]
    if not words:
        words = [w for w in re.findall(r"[A-Za-z0-9]+", cleaned) if len(w) >= 2]
    short_words = []
    for w in words[:3]:
        short_words.append(w.upper() if w.isupper() or w.lower() in ("http", "https", "tls", "sni", "ech", "sql", "api", "dns", "vm", "vms", "git", "cpu", "ram", "tcp", "udp", "quic", "jwt", "rest", "grpc") else w.capitalize())
    label = "_".join(short_words)[:24].strip("_") or "Video"
    return f"{next_num:02d}_{label}"


def _build_tiktok_caption(meta: dict[str, Any], timeline: dict[str, Any]) -> str:
    title = meta.get("selected_title") or timeline.get("title") or ""
    hook = ""
    beats = timeline.get("beats") or []
    if beats:
        hook = str(beats[0].get("caption_text", "")).strip()
    hashtags = " ".join((meta.get("hashtags") or ["#Tech", "#Coding", "#SoftwareEngineering"])[:5])
    lead = hook if (hook and len(hook) <= 130) else title[:120]
    return f"{lead}\n\nSave this for later & follow for more tech breakdowns 👇\n\n{hashtags}"


def _build_pinned_comments(idea: str, series: str) -> tuple[str, str]:
    short_topic = re.sub(r"\([^)]*\)", "", idea).strip()
    yt_pin = (
        f"Did you already know this about {short_topic}, or was something new for you? "
        f"Tell me in the comments — and check the full \"{series}\" playlist in the description for the next part!"
    )
    tt_pin = (
        f"Be honest: did you know this about {short_topic}? 👇 "
        "Drop the next tech topic you want explained in 60 seconds!"
    )
    return yt_pin, tt_pin


def _render_post_html(
    episode_id: str,
    folder_name: str,
    meta: dict[str, Any],
    timeline: dict[str, Any],
) -> str:
    idea = str(meta.get("idea") or timeline.get("idea") or timeline.get("title") or folder_name)
    series = str(timeline.get("series") or "Software Engineering")
    dur = round(float(timeline.get("total_duration_sec", 0)), 1)
    is_short = str(timeline.get("format", "short_9x16")).startswith("short")
    tiktok_monetizable = 61.0 <= dur <= 180.0

    yt_title = str(meta.get("selected_title") or idea)[:100]
    alt_titles: list[str] = [str(t)[:100] for t in (meta.get("title_variations_ctr") or [yt_title])]
    yt_desc = str(meta.get("description") or "")
    yt_tags = ", ".join(meta.get("tags") or [])
    tt_caption = _build_tiktok_caption(meta, timeline)
    tt_cover_hook = " ".join((timeline.get("thumbnail") or {}).get("headline_lines") or [idea[:28]])
    yt_pin, tt_pin = _build_pinned_comments(idea, series)

    esc = html.escape
    alt_title_blocks = "\n".join(
        f"""
        <div class="alt-row">
          <span class="alt-text" id="alt-{i}">{esc(t)}</span>
          <button class="copy-btn small" onclick="copyById('alt-{i}', this)">Copy</button>
        </div>"""
        for i, t in enumerate(alt_titles[:5])
    )

    return f"""<!DOCTYPE html>
<html lang="en" data-episode-id="{esc(episode_id)}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Post Pack — {esc(folder_name)}</title>
  <style>
    :root {{
      --bg: #e9dccb;
      --card: #f6ede0;
      --card2: #eadbc8;
      --border: #d2bfa6;
      --text: #3b2f26;
      --muted: #85715f;
      --cyan: #a1583a;
      --emerald: #5f7f4e;
      --amber: #b7791f;
      --crimson: #b4443c;
      --violet: #8a5a83;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 24px 18px 60px;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1080px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }}
    .hero {{
      background: linear-gradient(135deg, #f8f0e4, #ecd9c2);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 22px;
      display: grid;
      grid-template-columns: 1fr 220px;
      gap: 20px;
      align-items: center;
    }}
    @media (max-width: 760px) {{ .hero {{ grid-template-columns: 1fr; }} }}
    h1 {{ margin: 0 0 8px; font-size: 24px; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }}
    .badge {{
      font-size: 12px; font-weight: 700; padding: 5px 11px; border-radius: 999px;
      border: 1px solid var(--border); background: #eadbc8;
    }}
    .badge.ok {{ color: #3f5a32; border-color: #a9c294; background: #dfead3; }}
    .badge.warn {{ color: #7a4a10; border-color: #e2c27a; background: #f6e6bd; }}
    .thumb {{ width: 100%; border-radius: 12px; border: 1px solid var(--border); display: block; }}
    .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
    @media (max-width: 860px) {{ .grid2 {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
    }}
    .card h2 {{ margin: 0 0 14px; font-size: 18px; display: flex; align-items: center; justify-content: space-between; gap: 10px; }}
    .tag-yt {{ color: #b4443c; font-size: 13px; }}
    .tag-tt {{ color: var(--cyan); font-size: 13px; }}
    .field {{ margin-bottom: 14px; }}
    .field-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
    .field-label {{ font-size: 13px; font-weight: 700; color: #5a4636; }}
    .copy-box {{
      background: #fbf5ea;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
      font-size: 13.5px;
      white-space: pre-wrap;
      word-break: break-word;
      color: #3b2f26;
      max-height: 220px;
      overflow-y: auto;
    }}
    .copy-btn {{
      background: #a1583a;
      color: #fffaf3;
      border: none;
      border-radius: 8px;
      padding: 6px 14px;
      font-size: 12.5px;
      font-weight: 800;
      cursor: pointer;
    }}
    .copy-btn.copied {{ background: #5f7f4e; color: #fffaf3; }}
    .copy-btn.small {{ padding: 4px 10px; font-size: 12px; flex-shrink: 0; }}
    .btn-outline {{
      background: var(--card2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }}
    .alt-row {{
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      padding: 8px 10px; border-radius: 8px; background: #fbf5ea; border: 1px solid var(--border);
      margin-bottom: 6px; font-size: 13px;
    }}
    .time-banner {{
      padding: 14px 16px; border-radius: 12px; margin-bottom: 14px;
      background: #f1dcc4; border: 1px solid #d8b894;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
    }}
    .time-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    @media (max-width: 650px) {{ .time-grid {{ grid-template-columns: 1fr; }} }}
    .time-card {{ background: #fbf5ea; border: 1px solid var(--border); border-radius: 12px; padding: 14px; font-size: 13.5px; }}
    .time-card strong {{ color: var(--cyan); display: block; margin-bottom: 4px; }}
    .check-list {{ display: flex; flex-direction: column; gap: 9px; }}
    .check-item {{
      display: flex; align-items: flex-start; gap: 10px;
      padding: 10px 12px; border-radius: 10px; background: #fbf5ea; border: 1px solid var(--border);
      font-size: 13.5px; cursor: pointer;
    }}
    .check-item input {{ margin-top: 3px; width: 16px; height: 16px; accent-color: var(--emerald); flex-shrink: 0; }}
    .check-item.done {{ opacity: 0.55; text-decoration: line-through; }}
    .files-bar {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }}
    video.preview {{ width: 100%; max-height: 440px; border-radius: 12px; background: #000; margin-top: 10px; }}
    .toast {{
      position: fixed; bottom: 22px; right: 22px; background: #5f7f4e; color: #fffaf3;
      padding: 10px 18px; border-radius: 10px; font-weight: 800; font-size: 14px;
      box-shadow: 0 10px 30px rgba(80,55,35,0.25); opacity: 0; transition: opacity 0.2s; pointer-events: none;
    }}
    .toast.show {{ opacity: 1; }}
  </style>
</head>
<body>
  <div class="wrap">
    <!-- HEADER -->
    <section class="hero">
      <div>
        <div style="font-size:12px; color:var(--cyan); font-weight:800; letter-spacing:0.08em;">READY TO POST &middot; FOLDER: {esc(folder_name)}</div>
        <h1>{esc(yt_title)}</h1>
        <div class="badges">
          <span class="badge ok">Video: video.mp4 ({dur}s)</span>
          <span class="badge ok">Cover: cover.png</span>
          <span class="badge ok">Subtitles: subtitles.srt</span>
          <span class="badge {'ok' if tiktok_monetizable else 'warn'}">TikTok Money (&gt;60s): {'YES' if tiktok_monetizable else 'Under 60s'}</span>
          <span class="badge ok">YouTube {'Shorts' if is_short else 'Long Video'}: READY</span>
        </div>
        <div class="files-bar">
          <button class="btn-outline" onclick="togglePreview()">Preview Video Here</button>
          <button class="btn-outline" onclick="downloadReminder()">Add Posting Reminder to Calendar (.ics)</button>
        </div>
      </div>
      <img class="thumb" src="cover.png" alt="Cover" />
    </section>

    <div id="previewBox" class="card" style="display:none;">
      <h2>Video Preview</h2>
      <video class="preview" controls src="video.mp4"></video>
    </div>

    <!-- BEST TIME TO POST (NETHERLANDS TIME) -->
    <section class="card">
      <h2>Best Time to Post (Netherlands Time) <span id="nlClock" style="font-size:14px; color:var(--emerald);"></span></h2>
      <div class="time-banner">
        <div>
          <strong id="postAdviceTitle" style="font-size:15px;">Checking best window...</strong>
          <div id="postAdviceSub" style="font-size:13px; color:#5a4636;">English tech videos do best when Europe evening + US afternoon are both online.</div>
        </div>
        <button class="copy-btn" onclick="downloadReminder()">Set 19:00 NL Reminder</button>
      </div>
      <div class="time-grid">
        <div class="time-card">
          <strong>YouTube Shorts (NL Time)</strong>
          Best days: <b>Tuesday – Thursday</b><br/>
          Peak time: <b>18:00 – 20:30 NL</b><br/>
          Weekend peak: <b>15:00 – 17:30 NL</b>
        </div>
        <div class="time-card">
          <strong>TikTok (NL Time)</strong>
          Best days: <b>Tuesday – Thursday &amp; Sunday</b><br/>
          Peak time: <b>19:00 – 21:30 NL</b><br/>
          Weekend peak: <b>16:00 – 18:30 NL</b>
        </div>
      </div>
    </section>

    <!-- YOUTUBE + TIKTOK COPY PACKS -->
    <div class="grid2">
      <!-- YOUTUBE SHORTS -->
      <section class="card">
        <h2>YouTube {'Shorts' if is_short else 'Video'} <span class="tag-yt">1-Click Copy</span></h2>

        <div class="field">
          <div class="field-head">
            <span class="field-label">1. Title (Best Pick)</span>
            <button class="copy-btn" onclick="copyById('yt-title', this)">Copy Title</button>
          </div>
          <div class="copy-box" id="yt-title">{esc(yt_title)}</div>
        </div>

        <div class="field">
          <div class="field-head">
            <span class="field-label">2. Description (with Chapters &amp; Hashtags)</span>
            <button class="copy-btn" onclick="copyById('yt-desc', this)">Copy Description</button>
          </div>
          <div class="copy-box" id="yt-desc">{esc(yt_desc)}</div>
        </div>

        <div class="field">
          <div class="field-head">
            <span class="field-label">3. Tags (paste into YouTube Studio Tags box)</span>
            <button class="copy-btn" onclick="copyById('yt-tags', this)">Copy Tags</button>
          </div>
          <div class="copy-box" id="yt-tags">{esc(yt_tags)}</div>
        </div>

        <div class="field">
          <div class="field-head">
            <span class="field-label">4. First Comment to Pin (Boosts Replies!)</span>
            <button class="copy-btn" onclick="copyById('yt-pin', this)">Copy Comment</button>
          </div>
          <div class="copy-box" id="yt-pin">{esc(yt_pin)}</div>
        </div>

        <div class="field" style="margin-bottom:0;">
          <div class="field-head">
            <span class="field-label">Other Title Ideas (if you want to test)</span>
          </div>
          {alt_title_blocks}
        </div>
      </section>

      <!-- TIKTOK -->
      <section class="card">
        <h2>TikTok <span class="tag-tt">1-Click Copy</span></h2>

        <div class="field">
          <div class="field-head">
            <span class="field-label">1. TikTok Caption + Hashtags</span>
            <button class="copy-btn" onclick="copyById('tt-caption', this)">Copy Caption</button>
          </div>
          <div class="copy-box" id="tt-caption">{esc(tt_caption)}</div>
        </div>

        <div class="field">
          <div class="field-head">
            <span class="field-label">2. Short Cover Text (for TikTok Cover Picker)</span>
            <button class="copy-btn" onclick="copyById('tt-cover', this)">Copy Cover Text</button>
          </div>
          <div class="copy-box" id="tt-cover">{esc(tt_cover_hook)}</div>
        </div>

        <div class="field">
          <div class="field-head">
            <span class="field-label">3. First Comment to Pin on TikTok</span>
            <button class="copy-btn" onclick="copyById('tt-pin', this)">Copy Comment</button>
          </div>
          <div class="copy-box" id="tt-pin">{esc(tt_pin)}</div>
        </div>

        <div class="field" style="margin-bottom:0;">
          <div class="field-head">
            <span class="field-label">Important TikTok Settings Before Posting</span>
          </div>
          <div class="copy-box" style="color:#5a4636;">• Upload <b>video.mp4</b> directly (never with a YouTube/TikTok watermark).
• Turn <b>ON</b>: "Allow high-quality uploads" (under More options).
• Turn <b>OFF</b>: Auto-captions (big captions are already inside the video).
• Keep video <b>over 60 seconds</b> ({dur}s here) to earn money in TikTok Creator Rewards.
• Pick a clean cover frame or upload <b>cover.png</b>.</div>
        </div>
      </section>
    </div>

    <!-- POSTING CHECKLIST -->
    <section class="card">
      <h2>Posting Checklist (Click to Tick Off)</h2>
      <div class="check-list" id="checklist">
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span>Upload <b>video.mp4</b> to <b>YouTube Studio</b> (select "No, not made for kids", add to your <b>{esc(series)}</b> playlist, and upload <b>subtitles.srt</b>).</span></label>
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span>Paste YouTube <b>Title, Description, and Tags</b> using the 1-click Copy buttons above.</span></label>
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span>Upload the same clean <b>video.mp4</b> to <b>TikTok</b> (turn ON High-Quality Uploads, paste TikTok Caption + Hashtags).</span></label>
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span>Right after posting, add and <b>PIN your First Comment</b> on both YouTube and TikTok.</span></label>
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span><b>First 30–60 minutes:</b> reply to the first 3–5 comments (this helps the video reach more people fast).</span></label>
        <label class="check-item"><input type="checkbox" onchange="saveCheck(this)" /><span><b>After 24 hours:</b> if clicks are low on YouTube, try one of the backup titles above.</span></label>
      </div>
    </section>
  </div>

  <div id="toast" class="toast">Copied!</div>

  <script>
    function showToast(msg) {{
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 1400);
    }}

    async function copyById(id, btn) {{
      const text = document.getElementById(id).innerText;
      try {{
        await navigator.clipboard.writeText(text);
      }} catch (e) {{
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
      }}
      const old = btn.textContent;
      btn.textContent = 'Copied!';
      btn.classList.add('copied');
      showToast('Copied to clipboard!');
      setTimeout(() => {{
        btn.textContent = old;
        btn.classList.remove('copied');
      }}, 1400);
    }}

    function togglePreview() {{
      const el = document.getElementById('previewBox');
      el.style.display = el.style.display === 'none' ? 'block' : 'none';
    }}

    function saveCheck(cb) {{
      cb.closest('.check-item').classList.toggle('done', cb.checked);
    }}

    function updateNLClock() {{
      const now = new Date();
      const fmt = new Intl.DateTimeFormat('en-GB', {{
        timeZone: 'Europe/Amsterdam',
        weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false
      }});
      const parts = fmt.formatToParts(now);
      const hr = parseInt(parts.find(p => p.type === 'hour').value, 10);
      const day = parts.find(p => p.type === 'weekday').value;
      document.getElementById('nlClock').textContent = 'Now in NL: ' + fmt.format(now);

      const isWeekend = (day === 'Sat' || day === 'Sun');
      const inWindow = isWeekend ? (hr >= 15 && hr <= 18) : (hr >= 18 && hr <= 21);
      const titleEl = document.getElementById('postAdviceTitle');
      if (inWindow) {{
        titleEl.style.color = '#3f5a32';
        titleEl.textContent = 'GREAT TIME TO POST RIGHT NOW (NL Peak Window!)';
      }} else {{
        titleEl.style.color = '#a1583a';
        const nextSlot = isWeekend
          ? (hr < 15 ? 'Today at 16:00 NL' : 'Tomorrow at 18:30 NL')
          : (hr < 18 ? 'Today at 18:30 – 19:30 NL' : 'Tomorrow at 18:30 – 19:30 NL');
        titleEl.textContent = 'Next Best Time to Post: ' + nextSlot;
      }}
    }}

    function downloadReminder() {{
      // Create a 1-click .ics calendar reminder for 19:00 NL time today (or tomorrow if past 19:00)
      const now = new Date();
      const d = new Date(now);
      if (d.getHours() >= 19) d.setDate(d.getDate() + 1);
      const pad = n => String(n).padStart(2, '0');
      const ymd = d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate());
      const ics = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'BEGIN:VEVENT',
        'SUMMARY:Post Video: {esc(folder_name)} (YouTube Shorts + TikTok)',
        'DESCRIPTION:Open POST_ME.html in your output/{esc(folder_name)} folder to copy title, caption, tags & pinned comment.',
        'DTSTART;TZID=Europe/Amsterdam:' + ymd + 'T190000',
        'DTEND;TZID=Europe/Amsterdam:' + ymd + 'T191500',
        'BEGIN:VALARM',
        'TRIGGER:-PT10M',
        'ACTION:DISPLAY',
        'DESCRIPTION:10 minutes until best NL posting time!',
        'END:VALARM',
        'END:VEVENT',
        'END:VCALENDAR'
      ].join('\\r\\n');
      const blob = new Blob([ics], {{ type: 'text/calendar;charset=utf-8' }});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'Post_Reminder_{esc(folder_name)}.ics';
      a.click();
      showToast('Calendar reminder downloaded!');
    }}

    updateNLClock();
    setInterval(updateNLClock, 30000);
  </script>
</body>
</html>
"""


def export_post_pack(ep_dir: Path, project_root: Path) -> Path:
    """Export ONLY post-ready files into output/<NN_Short_Name>/ with POST_ME.html."""
    out_root = project_root / "output"
    out_root.mkdir(parents=True, exist_ok=True)

    timeline = json.loads((ep_dir / "timeline.json").read_text(encoding="utf-8"))
    meta_path = ep_dir / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    ep_id = ep_dir.name
    idea = str(meta.get("idea") or timeline.get("idea") or timeline.get("title") or ep_id)
    folder_name = make_short_folder_name(out_root, idea, ep_id)
    pack_dir = out_root / folder_name
    pack_dir.mkdir(parents=True, exist_ok=True)

    # Copy ONLY the 3 essential upload files with clean short names
    file_map = [
        (ep_dir / "renders" / f"{ep_id}_final.mp4", pack_dir / "video.mp4"),
        (ep_dir / "renders" / f"{ep_id}_thumbnail.png", pack_dir / "cover.png"),
        (ep_dir / "subtitles.srt", pack_dir / "subtitles.srt"),
    ]
    for src, dst in file_map:
        if src.exists():
            shutil.copy2(src, dst)

    # Generate 1-click Posting Helper page
    html_content = _render_post_html(ep_id, folder_name, meta, timeline)
    (pack_dir / "POST_ME.html").write_text(html_content, encoding="utf-8")

    print(f"[POST PACK] Saved ready-to-post folder -> {pack_dir}")
    return pack_dir

"""Lightweight local Web Studio server for the Automated Video Generator.

Runs on http://127.0.0.1:8765 using Python's built-in ThreadingHTTPServer (zero extra deps).
Supports HTTP Range video streaming, background video generation with live logs,
episode management, opening the output folder, and clean 1-click shutdown.
"""

from __future__ import annotations

import json
import mimetypes
import os
import shutil
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "output"
EPISODES_DIR = PROJECT_ROOT / "episodes"
PID_FILE = STUDIO_DIR / ".server.pid"

HOST = "127.0.0.1"
PORT = int(os.environ.get("EDUVID_PORT", "8765"))


class JobManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.status: str = "idle"  # idle | running | done | error | cancelled
        self.current_idea: str = ""
        self.started_at: float | None = None
        self.logs: list[str] = []
        self._proc: subprocess.Popen[str] | None = None

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "status": self.status,
                "idea": self.current_idea,
                "elapsed_sec": round(time.time() - self.started_at, 1) if self.started_at and self.status == "running" else 0,
                "logs": self.logs[-120:],
            }

    def start(self, payload: dict[str, Any]) -> tuple[bool, str]:
        with self._lock:
            if self.status == "running":
                return False, "A video is already being created. Please wait or click Stop Job first."
            idea = str(payload.get("idea", "")).strip()
            if not idea:
                return False, "Please enter a video idea."

            brief = {
                "idea": idea,
                "format": payload.get("format", "short"),
                "steps": payload.get("steps") or None,
                "transcript": payload.get("transcript") or None,
                "voice": payload.get("voice") or "am_michael",
                "series": payload.get("series") or "Software Architecture: Novice to Architect",
                "loop_ending": bool(payload.get("loop_ending", True)),
            }
            brief_file = STUDIO_DIR / "_active_brief.json"
            brief_file.write_text(json.dumps(brief, indent=2), encoding="utf-8")

            self.status = "running"
            self.current_idea = idea
            self.started_at = time.time()
            self.logs = [f"Starting video: {idea}"]

            t = threading.Thread(target=self._run_worker, args=(brief_file,), daemon=True)
            t.start()
            return True, "Started"

    def _run_worker(self, brief_file: Path) -> None:
        cmd = [sys.executable, str(PROJECT_ROOT / "generate.py"), "--brief", str(brief_file)]
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"

        try:
            proc = subprocess.Popen(
                cmd,
                cwd=str(PROJECT_ROOT),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
            )
            with self._lock:
                self._proc = proc

            assert proc.stdout is not None
            for raw_line in proc.stdout:
                line = raw_line.rstrip()
                if line:
                    with self._lock:
                        self.logs.append(line)
                        if len(self.logs) > 400:
                            self.logs = self.logs[-300:]

            rc = proc.wait()
            with self._lock:
                if self.status == "cancelled":
                    self.logs.append("Job stopped by user.")
                elif rc == 0:
                    self.status = "done"
                    self.logs.append("Video finished! Saved in output/ folder.")
                else:
                    self.status = "error"
                    self.logs.append(f"Generation stopped with exit code {rc}.")
                self._proc = None
        except Exception as exc:
            with self._lock:
                self.status = "error"
                self.logs.append(f"Error: {exc}")
                self._proc = None

    def cancel(self) -> None:
        with self._lock:
            if self._proc and self._proc.poll() is None:
                self.status = "cancelled"
                try:
                    if sys.platform == "win32":
                        subprocess.run(
                            ["taskkill", "/F", "/T", "/PID", str(self._proc.pid)],
                            capture_output=True,
                            check=False,
                        )
                    else:
                        self._proc.terminate()
                except Exception:
                    pass
                self._proc = None


JOBS = JobManager()
SERVER_REF: ThreadingHTTPServer | None = None


def list_videos() -> list[dict[str, Any]]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []
    for sub in sorted(OUTPUT_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not sub.is_dir():
            continue
        mp4 = sub / "video.mp4"
        if not mp4.exists():
            continue
        folder = sub.name
        thumb = sub / "cover.png"
        post_html = sub / "POST_ME.html"
        srt = sub / "subtitles.srt"

        # Read episode_id marker from POST_ME.html to pull metadata if available
        ep_id = ""
        title = folder.replace("_", " ")
        duration_sec = 0.0
        fmt = "short_9x16"
        if post_html.exists():
            txt = post_html.read_text(encoding="utf-8", errors="ignore")
            import re

            m_ep = re.search(r'data-episode-id="([^"]+)"', txt)
            if m_ep:
                ep_id = m_ep.group(1)
            m_h1 = re.search(r"<h1>([^<]+)</h1>", txt)
            if m_h1:
                import html as _html

                title = _html.unescape(m_h1.group(1))
            m_dur = re.search(r"video\.mp4 \(([0-9.]+)s\)", txt)
            if m_dur:
                duration_sec = float(m_dur.group(1))
            if "YouTube Long Video" in txt:
                fmt = "long_16x9"

        items.append(
            {
                "folder": folder,
                "episode_id": ep_id,
                "title": title,
                "format": fmt,
                "duration_sec": duration_sec,
                "size_mb": round(mp4.stat().st_size / (1024 * 1024), 1),
                "video_url": f"/output/{folder}/video.mp4",
                "thumbnail_url": f"/output/{folder}/cover.png" if thumb.exists() else "",
                "post_html_url": f"/output/{folder}/POST_ME.html" if post_html.exists() else "",
                "has_srt": srt.exists(),
            }
        )
    return items


class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return  # Keep console clean

    def _send_json(self, data: Any, status: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _serve_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        mime, _ = mimetypes.guess_type(str(path))
        mime = mime or "application/octet-stream"
        file_size = path.stat().st_size
        range_hdr = self.headers.get("Range")

        if range_hdr and range_hdr.startswith("bytes="):
            part = range_hdr.replace("bytes=", "").split(",")[0]
            start_s, _, end_s = part.partition("-")
            start = int(start_s) if start_s else 0
            end = int(end_s) if end_s else file_size - 1
            end = min(end, file_size - 1)
            length = max(0, end - start + 1)

            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Type", mime)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()

            with open(path, "rb") as f:
                f.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(262144, remaining))
                    if not chunk:
                        break
                    try:
                        self.wfile.write(chunk)
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                        break
                    remaining -= len(chunk)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(file_size))
        self.end_headers()
        with open(path, "rb") as f:
            while True:
                chunk = f.read(262144)
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    break

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._serve_file(STUDIO_DIR / "index.html")
            return
        if path == "/api/videos":
            self._send_json({"videos": list_videos(), "output_dir": str(OUTPUT_DIR)})
            return
        if path == "/api/status":
            self._send_json(JOBS.snapshot())
            return
        if path.startswith("/output/"):
            rel_parts = [p for p in Path(unquote(path[len("/output/") :])).parts if p not in ("", ".", "..")]
            target = (OUTPUT_DIR.joinpath(*rel_parts)).resolve()
            if OUTPUT_DIR.resolve() not in target.parents:
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            self._serve_file(target)
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/generate":
            payload = self._read_json()
            ok, msg = JOBS.start(payload)
            self._send_json({"ok": ok, "message": msg}, status=200 if ok else 400)
            return

        if path == "/api/cancel":
            JOBS.cancel()
            self._send_json({"ok": True})
            return

        if path == "/api/open-output":
            payload = self._read_json()
            folder = Path(str(payload.get("folder", ""))).name
            target = (OUTPUT_DIR / folder) if folder else OUTPUT_DIR
            target.mkdir(parents=True, exist_ok=True)
            if sys.platform == "win32":
                os.startfile(str(target))  # type: ignore[attr-defined]
            self._send_json({"ok": True})
            return

        if path == "/api/delete":
            payload = self._read_json()
            folder = Path(str(payload.get("folder", ""))).name
            ep_id = Path(str(payload.get("episode_id", ""))).name
            if not folder:
                self._send_json({"ok": False, "message": "Invalid folder"}, status=400)
                return
            pack_dir = OUTPUT_DIR / folder
            if pack_dir.exists() and pack_dir.is_dir():
                shutil.rmtree(pack_dir, ignore_errors=True)
            if ep_id:
                ep_dir = EPISODES_DIR / ep_id
                if ep_dir.exists() and ep_dir.is_dir():
                    shutil.rmtree(ep_dir, ignore_errors=True)
            self._send_json({"ok": True})
            return

        if path == "/api/shutdown":
            JOBS.cancel()
            self._send_json({"ok": True, "message": "Stopping server..."})

            def _stop() -> None:
                time.sleep(0.3)
                if SERVER_REF is not None:
                    SERVER_REF.shutdown()

            threading.Thread(target=_stop, daemon=True).start()
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def main() -> None:
    global SERVER_REF
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")

    SERVER_REF = ThreadingHTTPServer((HOST, PORT), StudioHandler)
    print(f"EduVid Studio running at http://{HOST}:{PORT}", flush=True)
    try:
        SERVER_REF.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        JOBS.cancel()
        if PID_FILE.exists():
            try:
                PID_FILE.unlink()
            except Exception:
                pass


if __name__ == "__main__":
    main()

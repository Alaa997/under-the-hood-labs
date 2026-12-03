"""Phase 0 Environment, Library, Asset, and Credential Verification Audit."""

from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from state_manager import REPO_ROOT, load_state, save_state

load_dotenv(REPO_ROOT / ".env")

# Ensure user-space TinyTeX and portable gh CLI are discoverable in current process
for _extra_bin in (
    Path(os.environ.get("APPDATA", "")) / "TinyTeX" / "bin" / "windows",
    Path(os.environ.get("LOCALAPPDATA", "")) / "gh-cli" / "bin",
):
    if _extra_bin.exists() and str(_extra_bin) not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_extra_bin}{os.pathsep}{os.environ.get('PATH', '')}"


def _cmd_version(cmd: list[str], timeout: int = 45) -> str | None:
    try:
        resolved = shutil.which(cmd[0]) or cmd[0]
        res = subprocess.run([resolved, *cmd[1:]], capture_output=True, text=True, timeout=timeout)
        if res.returncode == 0:
            lines = [ln.strip() for ln in (res.stdout or res.stderr).splitlines() if ln.strip()]
            return lines[0] if lines else "ok"
    except Exception:
        return None
    return None


def _check_ffmpeg_capabilities() -> dict[str, bool]:
    res = subprocess.run(["ffmpeg", "-buildconf"], capture_output=True, text=True, timeout=15)
    conf = res.stdout + res.stderr
    filters = subprocess.run(["ffmpeg", "-filters"], capture_output=True, text=True, timeout=15).stdout
    return {
        "libx264": "--enable-libx264" in conf,
        "libx265": "--enable-libx265" in conf,
        "libfreetype": "--enable-libfreetype" in conf,
        "libass": "--enable-libass" in conf,
        "loudnorm": "loudnorm" in filters,
        "sidechaincompress": "sidechaincompress" in filters,
        "deesser": "deesser" in filters,
    }


def _check_python_modules() -> dict[str, str]:
    modules = [
        "manim",
        "cairo",
        "manimpango",
        "ffmpeg",
        "moviepy",
        "pydub",
        "librosa",
        "scipy",
        "numpy",
        "soundfile",
        "cv2",
        "PIL",
        "openai",
        "elevenlabs",
        "whisperx",
        "faster_whisper",
        "torch",
    ]
    out: dict[str, str] = {}
    for mod in modules:
        try:
            m = importlib.import_module(mod)
            out[mod] = str(getattr(m, "__version__", "installed"))
        except Exception as exc:
            out[mod] = f"MISSING ({type(exc).__name__})"
    return out


def run_audit(update_state: bool = True) -> dict[str, Any]:
    tools = {
        "python": _cmd_version([str(REPO_ROOT / ".venv" / "Scripts" / "python.exe"), "--version"]),
        "manim_cli": _cmd_version([str(REPO_ROOT / ".venv" / "Scripts" / "manim.exe"), "--version"]),
        "node": _cmd_version(["node", "--version"]),
        "npm": _cmd_version(["npm", "--version"]),
        "ffmpeg": _cmd_version(["ffmpeg", "-version"]),
        "ffprobe": _cmd_version(["ffprobe", "-version"]),
        "git": _cmd_version(["git", "--version"]),
        "git_lfs": _cmd_version(["git", "lfs", "version"]),
        "gh": _cmd_version(["gh", "--version"]) or _cmd_version([str(Path(os.environ.get("LOCALAPPDATA", "")) / "gh-cli" / "bin" / "gh.exe"), "--version"]),
        "latex": _cmd_version(["latex", "--version"]) or _cmd_version(["pdflatex", "--version"]),
        "dvisvgm": _cmd_version(["dvisvgm", "--version"]),
    }

    py_mods = _check_python_modules()
    ffmpeg_caps = _check_ffmpeg_capabilities()

    remotion_dir = REPO_ROOT / "engines" / "remotion_studio"
    remotion_ok = (remotion_dir / "node_modules" / "remotion" / "package.json").exists()

    fonts_present = sorted(p.name for p in (REPO_ROOT / "shared_assets" / "fonts").glob("*.ttf"))
    sfx_present = sorted(p.name for p in (REPO_ROOT / "shared_assets" / "sfx").glob("*.wav"))
    music_present = sorted(p.name for p in (REPO_ROOT / "shared_assets" / "music").glob("*.wav"))

    # Credential presence check (never logs secret values)
    git_remote = subprocess.run(["git", "remote", "-v"], cwd=str(REPO_ROOT), capture_output=True, text=True).stdout.strip()
    creds = {
        "ELEVENLABS_API_KEY": bool(os.getenv("ELEVENLABS_API_KEY", "").strip()),
        "OPENAI_API_KEY": bool(os.getenv("OPENAI_API_KEY", "").strip()),
        "GITHUB_REPO_URL": bool(os.getenv("GITHUB_REPO_URL", "").strip()) or ("origin" in git_remote),
    }
    tts_ready = creds["ELEVENLABS_API_KEY"] or creds["OPENAI_API_KEY"]
    github_ready = creds["GITHUB_REPO_URL"]

    core_env_ready = (
        tools["manim_cli"] is not None
        and tools["ffmpeg"] is not None
        and tools["git_lfs"] is not None
        and remotion_ok
        and all(ffmpeg_caps.values())
        and not py_mods["manim"].startswith("MISSING")
        and (not py_mods["whisperx"].startswith("MISSING") or not py_mods["faster_whisper"].startswith("MISSING"))
        and len(fonts_present) >= 6
        and len(sfx_present) >= 12
        and len(music_present) >= 1
    )

    if update_state:
        state = load_state()
        state["phase_0_environment_ready"] = bool(core_env_ready)
        state["github_remote_configured"] = bool(github_ready)
        save_state(state)

    return {
        "phase_0_environment_ready": core_env_ready,
        "tts_credentials_ready": tts_ready,
        "github_remote_configured": github_ready,
        "credentials_present": creds,
        "tools": tools,
        "ffmpeg_capabilities": ffmpeg_caps,
        "python_modules": py_mods,
        "remotion_installed": remotion_ok,
        "assets": {
            "fonts_count": len(fonts_present),
            "fonts": fonts_present,
            "sfx_count": len(sfx_present),
            "music_count": len(music_present),
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_audit(update_state=True), indent=2))

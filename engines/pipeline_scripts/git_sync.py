"""Step 7 GitHub Cloud Sync, Release Upload, Checksum Verification & Local Render Cache Purge."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from dotenv import load_dotenv

from qa_verifier import run_qa
from state_manager import REPO_ROOT, get_episode_dir, load_state, mark_step_completed, save_state

load_dotenv(REPO_ROOT / ".env")

# Ensure portable user-space gh CLI is discoverable even in shells opened prior to Phase 0
_localappdata = os.environ.get("LOCALAPPDATA", "")
if _localappdata:
    _gh_bin = Path(_localappdata) / "gh-cli" / "bin"
    if _gh_bin.exists() and str(_gh_bin) not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_gh_bin}{os.pathsep}{os.environ.get('PATH', '')}"


def _run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, check=check)


def configure_remote() -> bool:
    url = os.getenv("GITHUB_REPO_URL", "").strip()
    remotes = _run(["git", "remote", "-v"], check=False).stdout
    if "origin" in remotes:
        return True
    if not url:
        return False
    _run(["git", "remote", "add", "origin", url])
    state = load_state()
    state["github_remote_configured"] = True
    save_state(state)
    return True


def sync_episode(episode_id: str, upload_release: bool = True, purge_renders: bool = True) -> dict[str, object]:
    qa = run_qa(episode_id)
    if not qa["passed"]:
        raise RuntimeError(f"QA Gate FAILED for {episode_id}: {qa['failures']}")

    ep_dir = get_episode_dir(episode_id)
    state = load_state()
    batch_num = state["episodes"][episode_id]["batch"]
    remote_ok = configure_remote()
    if not remote_ok:
        raise RuntimeError("GitHub remote is not configured. Set GITHUB_REPO_URL in .env or environment.")

    # Stage source, configs, metadata, lead magnet, and state
    _run(["git", "add", "production_state.json", "config/", "engines/", str(ep_dir.relative_to(REPO_ROOT))])
    diff_check = _run(["git", "diff", "--cached", "--quiet"], check=False)
    if diff_check.returncode != 0:
        _run(["git", "commit", "-m", f"feat({episode_id}): broadcast deliverable QA_PASSED (Batch {batch_num})"])

    commit_sha = _run(["git", "rev-parse", "HEAD"]).stdout.strip()
    _run(["git", "push", "-u", "origin", "main"])

    # Optionally upload heavy master MP4 to Batch GitHub Release via gh CLI
    release_tag = f"batch-{batch_num}"
    mp4_path = ep_dir / "final_9x16.mp4"
    release_uploaded = False
    if upload_release and shutil.which("gh"):
        rel_check = _run(["gh", "release", "view", release_tag], check=False)
        if rel_check.returncode != 0:
            _run(["gh", "release", "create", release_tag, "--title", f"Batch {batch_num} Master Deliverables", "--notes", f"Broadcast 1080x1920 60FPS masters for Batch {batch_num}."], check=False)
        up = _run(["gh", "release", "upload", release_tag, f"{mp4_path}#{episode_id}_final_9x16.mp4", "--clobber"], check=False)
        release_uploaded = up.returncode == 0

    # Record final STEP_7_QA_AND_SYNC atomically and push state update
    mark_step_completed(
        episode_id,
        "STEP_7_QA_AND_SYNC",
        status="QA_PASSED",
        checksum_sha256=str(qa["checksum_sha256"]),
        duration_sec=float(qa["probe"]["duration_sec"]),
        lufs_integrated=float(qa["loudness"]["integrated_lufs"]),
        github_commit_sha=commit_sha,
        notes=f"Synced to origin/main (release={release_tag if release_uploaded else 'git-lfs'})",
    )
    _run(["git", "add", "production_state.json"])
    if _run(["git", "diff", "--cached", "--quiet"], check=False).returncode != 0:
        _run(["git", "commit", "-m", f"chore(state): mark {episode_id} QA_PASSED"])
        _run(["git", "push", "origin", "main"])

    # Purge local intermediate /renders/ frames ONLY after verified push
    purged_bytes = 0
    if purge_renders:
        renders_dir = ep_dir / "renders"
        if renders_dir.exists():
            for p in renders_dir.rglob("*"):
                if p.is_file() and p.name != ".gitkeep":
                    purged_bytes += p.stat().st_size
                    p.unlink()

    return {
        "episode_id": episode_id,
        "commit_sha": commit_sha,
        "checksum_sha256": qa["checksum_sha256"],
        "release_uploaded": release_uploaded,
        "purged_render_bytes": purged_bytes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 7: Verify QA, sync to GitHub, and purge intermediate renders")
    parser.add_argument("episode_id")
    parser.add_argument("--no-release", action="store_true")
    parser.add_argument("--keep-renders", action="store_true")
    args = parser.parse_args()
    res = sync_episode(args.episode_id, upload_release=not args.no_release, purge_renders=not args.keep_renders)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

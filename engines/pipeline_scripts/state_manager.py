"""Atomic state machine controller for production_state.json and episode manifest."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
STATE_PATH = REPO_ROOT / "production_state.json"
MANIFEST_PATH = REPO_ROOT / "config" / "episode_manifest.json"

ATOMIC_STEPS = [
    "STEP_1_ARCHITECT",
    "STEP_2_SCRIPT",
    "STEP_3_AUDIO",
    "STEP_4_VISUALS",
    "STEP_5_COMPOSITE",
    "STEP_6_GROWTH_ASSETS",
    "STEP_7_QA_AND_SYNC",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        raise FileNotFoundError(f"State file not found: {STATE_PATH}")
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict[str, Any]) -> None:
    """Atomically persist production_state.json via temp file + os.replace."""
    state["last_updated_utc"] = utc_now_iso()
    payload = json.dumps(state, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".state_", suffix=".tmp", dir=str(REPO_ROOT))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_f:
            tmp_f.write(payload)
            tmp_f.flush()
            os.fsync(tmp_f.fileno())
        os.replace(tmp_name, STATE_PATH)
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


def get_episode_dir(episode_id: str) -> Path:
    manifest = load_manifest()
    if episode_id not in manifest["episodes"]:
        raise KeyError(f"Unknown episode_id: {episode_id}")
    folder = manifest["episodes"][episode_id]["folder"]
    ep_dir = REPO_ROOT / "episodes" / folder
    for sub in ("audio", "renders", "lead_magnet"):
        (ep_dir / sub).mkdir(parents=True, exist_ok=True)
    return ep_dir


def mark_step_completed(
    episode_id: str,
    step: str,
    status: str | None = None,
    checksum_sha256: str | None = None,
    duration_sec: float | None = None,
    lufs_integrated: float | None = None,
    github_commit_sha: str | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    if step not in ATOMIC_STEPS:
        raise ValueError(f"Invalid step '{step}'. Must be one of {ATOMIC_STEPS}")
    state = load_state()
    ep = state["episodes"][episode_id]
    if step not in ep["completed_steps"]:
        ep["completed_steps"].append(step)
    # Preserve canonical step ordering
    ep["completed_steps"] = [s for s in ATOMIC_STEPS if s in ep["completed_steps"]]

    if status:
        ep["status"] = status
    elif step == "STEP_7_QA_AND_SYNC":
        ep["status"] = "QA_PASSED"
    else:
        ep["status"] = "IN_PROGRESS"

    if checksum_sha256 is not None:
        ep["checksum_sha256"] = checksum_sha256
    if duration_sec is not None:
        ep["duration_sec"] = round(float(duration_sec), 2)
    if lufs_integrated is not None:
        ep["lufs_integrated"] = round(float(lufs_integrated), 2)
    if github_commit_sha is not None:
        ep["github_commit_sha"] = github_commit_sha
    if notes is not None:
        ep["notes"] = notes

    # Advance active pointer when an episode finishes STEP_7_QA_AND_SYNC
    if ep["status"] == "QA_PASSED":
        manifest = load_manifest()
        order = manifest["execution_order"]
        for nxt in order:
            if state["episodes"][nxt]["status"] != "QA_PASSED":
                state["active_episode_id"] = nxt
                state["active_batch"] = state["episodes"][nxt]["batch"]
                break

    save_state(state)
    return state


def next_incomplete_step(episode_id: str) -> str | None:
    state = load_state()
    done = set(state["episodes"][episode_id]["completed_steps"])
    for step in ATOMIC_STEPS:
        if step not in done:
            return step
    return None


def reset_episode(episode_id: str, from_step: str | None = None) -> dict[str, Any]:
    state = load_state()
    ep = state["episodes"][episode_id]
    if from_step is None:
        ep["completed_steps"] = []
        ep["status"] = "PENDING"
        ep["checksum_sha256"] = None
        ep["duration_sec"] = None
        ep["lufs_integrated"] = None
    else:
        idx = ATOMIC_STEPS.index(from_step)
        keep = set(ATOMIC_STEPS[:idx])
        ep["completed_steps"] = [s for s in ep["completed_steps"] if s in keep]
        ep["status"] = "IN_PROGRESS" if ep["completed_steps"] else "PENDING"
    state["active_episode_id"] = episode_id
    state["active_batch"] = ep["batch"]
    save_state(state)
    return state


def print_status_table() -> None:
    state = load_state()
    manifest = load_manifest()
    completed_count = sum(1 for e in state["episodes"].values() if e["status"] == "QA_PASSED")
    print(f"Studio Version: {state['project_version']} | Completed: {completed_count} / 20")
    print(f"Phase 0 Ready: {state['phase_0_environment_ready']} | GitHub Configured: {state['github_remote_configured']}")
    print(f"Active Batch: {state['active_batch']} | Active Episode: {state['active_episode_id']}")
    print("-" * 108)
    print(f"{'ID':<6} {'B':<2} {'Status':<12} {'Steps':<6} {'Dur(s)':<7} {'LUFS':<7} {'Commit':<9} {'Topic'}")
    print("-" * 108)
    for ep_id in manifest["execution_order"]:
        ep = state["episodes"][ep_id]
        meta = manifest["episodes"][ep_id]
        dur = f"{ep['duration_sec']:.1f}" if ep["duration_sec"] is not None else "-"
        lufs = f"{ep['lufs_integrated']:.1f}" if ep["lufs_integrated"] is not None else "-"
        sha = (ep["github_commit_sha"] or "-")[:7]
        print(
            f"{ep_id:<6} {ep['batch']:<2} {ep['status']:<12} "
            f"{len(ep['completed_steps'])}/7   {dur:<7} {lufs:<7} {sha:<9} {meta['topic'][:44]}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Tech Shorts Studio State Machine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Print 20-episode status manifest")
    sub.add_parser("next", help="Print active episode and next incomplete step")

    p_mark = sub.add_parser("mark-step", help="Atomically record completed step")
    p_mark.add_argument("episode_id")
    p_mark.add_argument("step", choices=ATOMIC_STEPS)
    p_mark.add_argument("--status")
    p_mark.add_argument("--checksum")
    p_mark.add_argument("--duration", type=float)
    p_mark.add_argument("--lufs", type=float)
    p_mark.add_argument("--commit")
    p_mark.add_argument("--notes")

    p_retry = sub.add_parser("retry", help="Reset episode from a step (or all steps)")
    p_retry.add_argument("episode_id")
    p_retry.add_argument("--from-step", choices=ATOMIC_STEPS, default=None)

    args = parser.parse_args()
    if args.cmd == "status":
        print_status_table()
    elif args.cmd == "next":
        st = load_state()
        ep_id = st["active_episode_id"]
        nxt = next_incomplete_step(ep_id)
        print(json.dumps({"active_episode_id": ep_id, "next_step": nxt, "episode_dir": str(get_episode_dir(ep_id))}, indent=2))
    elif args.cmd == "mark-step":
        mark_step_completed(
            args.episode_id,
            args.step,
            status=args.status,
            checksum_sha256=args.checksum,
            duration_sec=args.duration,
            lufs_integrated=args.lufs,
            github_commit_sha=args.commit,
            notes=args.notes,
        )
        print(f"Updated {args.episode_id} -> {args.step}")
    elif args.cmd == "retry":
        reset_episode(args.episode_id, args.from_step)
        print(f"Reset {args.episode_id} (from={args.from_step or 'ALL'})")


if __name__ == "__main__":
    main()

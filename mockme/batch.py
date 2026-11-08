# AI-assisted: Claude Code, 2026-11-06. Prompt: pasted Checkpoint 3 plan, see AI_CITATIONS.md
"""Batch runner: N sessions across all four profiles, both judges, one results file.

Usage (Checkpoint 3 demo):
    python -m mockme.batch --sessions 4
    python -m mockme.batch --resume <batch_id>

Sessions go round robin through the profiles, so counts differ by at most one.
Every profile in a round shares a seed and therefore a problem, which keeps the
problem from being a difference between profiles.

The whole plan is written to data/results/<batch_id>.json before the first API
call, and the file is rewritten after every step. Resume goes by the output
files (proposal, Reliability): a complete transcript or feedback file is reused,
and anything missing or failed is run again.
"""
import argparse
import json
import os
import random
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from . import config
from .data import load_profiles
from .judge import JUDGES, feedback_path, judge_transcript
from .llm import LLMClient
from .session import new_session_id, run_session, transcript_path, write_json


def new_batch_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"b-{stamp}-{secrets.token_hex(3)}"


def results_path(batch_id: str, out_dir: Path = config.RESULTS_DIR) -> Path:
    return Path(out_dir) / f"{batch_id}.json"


def plan_batch(sessions: int, base_seed: int, model: str) -> dict:
    """Lay out every session before any API call, so an interrupted batch can
    be finished exactly as it was planned."""
    profile_ids = list(load_profiles())
    rows = []
    for i in range(sessions):
        round_index, slot = divmod(i, len(profile_ids))
        rows.append({
            "session_id": new_session_id(),
            "profile_id": profile_ids[slot],
            "seed": base_seed + round_index,
            "status": "pending",
            "question_ids": [],
            "transcript_path": None,
            **{f"{judge}_feedback": None for judge in JUDGES},
        })
    return {
        "batch_id": new_batch_id(),
        "model": model,
        "base_seed": base_seed,
        "created": datetime.now(timezone.utc).isoformat(),
        "sessions": rows,
    }


def _load_if_complete(path: Path) -> dict | None:
    if not path.exists():
        return None
    saved = json.loads(path.read_text(encoding="utf-8"))
    return saved if saved.get("status") == "complete" else None


def _run_row(
    row: dict,
    client: LLMClient,
    transcripts_dir: Path,
    feedback_dir: Path,
    save: Callable[[], None],
    log: Callable[[str], None],
) -> None:
    """Bring one session up to date, doing only the steps with no complete file."""
    session_id = row["session_id"]
    row.pop("error", None)

    path = transcript_path(session_id, transcripts_dir)
    transcript = _load_if_complete(path)
    if transcript is None:
        transcript = run_session(
            row["profile_id"], client,
            out_dir=transcripts_dir, session_id=session_id, seed=row["seed"],
        )
        log(f"    transcript {transcript['status']}: {path.name}")
    row["transcript_path"] = os.path.relpath(path, config.ROOT)
    row["question_ids"] = [t["question_id"] for t in transcript["turns"]]
    if transcript["status"] != "complete":
        row["status"] = "failed"
        row["error"] = transcript["error"]
        save()
        return
    save()

    errors = []
    for judge in JUDGES:
        out = feedback_path(session_id, judge, feedback_dir)
        feedback = _load_if_complete(out)
        if feedback is None:
            feedback = judge_transcript(transcript, judge, client, feedback_dir)
            log(f"    {judge} feedback {feedback['status']}: {out.name}")
        row[f"{judge}_feedback"] = feedback["feedback_text"]
        if feedback["status"] != "complete":
            errors.append(f"{judge}: {feedback['error']}")
        save()

    row["status"] = "failed" if errors else "complete"
    if errors:
        row["error"] = "; ".join(errors)
    save()


def run_batch(
    batch: dict,
    client: LLMClient,
    results_dir: Path = config.RESULTS_DIR,
    transcripts_dir: Path = config.TRANSCRIPTS_DIR,
    feedback_dir: Path = config.FEEDBACK_DIR,
    log: Callable[[str], None] = lambda msg: print(msg, flush=True),
) -> dict:
    """Run every unfinished session. A failed session is recorded and the batch
    moves on, so one bad call never costs the rest of the run."""
    if client.model != batch["model"]:
        raise ValueError(
            f"batch {batch['batch_id']} was run on {batch['model']}, not {client.model}; "
            "mixing models would corrupt the comparison"
        )
    path = results_path(batch["batch_id"], results_dir)

    def save() -> None:
        write_json(path, batch)

    save()
    rows = batch["sessions"]
    for n, row in enumerate(rows, start=1):
        label = f"[{n}/{len(rows)}] {row['profile_id']} {row['session_id']}"
        if row["status"] == "complete" and _row_files_complete(row, transcripts_dir, feedback_dir):
            log(f"{label}: skipped, already complete")
            continue
        log(f"{label}: running")
        _run_row(row, client, transcripts_dir, feedback_dir, save, log)
    return batch


def _row_files_complete(row: dict, transcripts_dir: Path, feedback_dir: Path) -> bool:
    session_id = row["session_id"]
    paths = [transcript_path(session_id, transcripts_dir)]
    paths += [feedback_path(session_id, judge, feedback_dir) for judge in JUDGES]
    return all(_load_if_complete(p) is not None for p in paths)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a batch of sessions through both judges.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sessions", type=int, help="number of sessions, spread across all profiles")
    mode.add_argument("--resume", metavar="BATCH_ID", help="finish an interrupted or failed batch")
    parser.add_argument("--seed", type=int, help="base seed for question selection")
    args = parser.parse_args(argv)

    if args.sessions is not None and args.sessions < 1:
        parser.error("--sessions must be at least 1")
    if args.resume and args.seed is not None:
        parser.error("--seed cannot be used with --resume; the batch keeps its own seeds")

    client = LLMClient()
    if args.resume:
        path = results_path(args.resume)
        if not path.exists():
            parser.error(f"no results file at {path}")
        batch = json.loads(path.read_text(encoding="utf-8"))
    else:
        seed = args.seed if args.seed is not None else random.randrange(2**32)
        batch = plan_batch(args.sessions, seed, client.model)

    batch_id = batch["batch_id"]
    print(f"Batch {batch_id}: {len(batch['sessions'])} sessions on {batch['model']}", flush=True)
    try:
        run_batch(batch, client)
    except KeyboardInterrupt:
        print(f"\nInterrupted. Finish it with: python -m mockme.batch --resume {batch_id}")
        return 130

    failed = [row for row in batch["sessions"] if row["status"] != "complete"]
    print(f"\n{len(batch['sessions']) - len(failed)} complete, {len(failed)} failed")
    for row in failed:
        print(f"  {row['session_id']} ({row['profile_id']}): {row.get('error')}")
    print(f"Results written to {results_path(batch_id).relative_to(config.ROOT)}")
    if failed:
        print(f"Retry the failures with: python -m mockme.batch --resume {batch_id}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

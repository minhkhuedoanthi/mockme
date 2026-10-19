# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Session runner: one complete simulated interview, written to a JSON file.

Usage (Checkpoint 1 demo):
    python -m mockme.session --profile no_assumptions
"""
import argparse
import json
import random
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config, simulator
from .data import get_profile, load_profiles, load_questions, select_questions
from .llm import LLMClient


def new_session_id() -> str:
    # Deliberately does not contain the profile id, so the id is safe to show
    # anywhere the judge's inputs are displayed.
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"s-{stamp}-{secrets.token_hex(3)}"


def transcript_path(session_id: str, out_dir: Path = config.TRANSCRIPTS_DIR) -> Path:
    return Path(out_dir) / f"{session_id}.json"


def write_json(path: Path, obj: dict) -> None:
    """Write via a temp file and rename, so a crash never leaves half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def run_session(
    profile_id: str,
    client: LLMClient,
    questions: list[dict] | None = None,
    profile: dict | None = None,
    out_dir: Path = config.TRANSCRIPTS_DIR,
    session_id: str | None = None,
    on_turn=None,
    seed: int | None = None,
) -> dict:
    """Walk the questions in order, call the simulator for each, save the transcript.

    If a call fails after retries, the session stops, the partial transcript is
    saved with status "failed" and the error, and the failure is returned
    rather than raised.
    """
    # AI-assisted: Claude Code, 2026-10-18. Prompt: "one interview should only take 30 minute ish"
    # Without explicit questions, draw this session's set from the bank. The seed
    # is saved in the transcript so the selection can be reproduced.
    if seed is None:
        seed = random.randrange(2**32)
    if questions is None:
        questions = select_questions(load_questions(), random.Random(seed))
    profile = profile if profile is not None else get_profile(profile_id)
    session_id = session_id or new_session_id()

    transcript = {
        "session_id": session_id,
        "profile_id": profile_id,
        "model": client.model,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "status": "in_progress",
        "turns": [],
    }

    for q in questions:
        result = simulator.answer(client, profile, transcript["turns"], q["text"], session_id)
        if not result.ok:
            transcript["status"] = "failed"
            transcript["error"] = f"question {q['id']}: {result.error}"
            break
        turn = {"question_id": q["id"], "question_text": q["text"], "answer": result.text}
        transcript["turns"].append(turn)
        if on_turn:
            on_turn(len(transcript["turns"]), len(questions), turn)
    else:
        transcript["status"] = "complete"

    write_json(transcript_path(session_id, out_dir), transcript)
    return transcript


def _print_turn(n: int, total: int, turn: dict) -> None:
    print(f"\n--- Question {n}/{total} [{turn['question_id']}] ---")
    print(turn["question_text"])
    print(f"\n{turn['answer']}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one simulated interview session.")
    parser.add_argument("--profile", required=True, choices=list(load_profiles()))
    parser.add_argument("--seed", type=int, help="reproduce a previous question selection")
    args = parser.parse_args(argv)

    client = LLMClient()
    print(f"Running session with profile '{args.profile}' on model {client.model}", flush=True)
    transcript = run_session(args.profile, client, on_turn=_print_turn, seed=args.seed)
    path = transcript_path(transcript["session_id"])
    print(f"\nStatus: {transcript['status']}")
    if transcript["status"] != "complete":
        print(f"Error: {transcript['error']}")
    print(f"Transcript written to {path.relative_to(config.ROOT)}")
    return 0 if transcript["status"] == "complete" else 1


if __name__ == "__main__":
    sys.exit(main())

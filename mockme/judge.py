# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Judge agents: the designed judge and the one-line baseline.

Blindness: the judge prompt is built only from each turn's question text and
answer. The profile id, session id, model, and every other transcript field
are never passed in. tests/test_judge.py checks this.

Usage (Checkpoint 2 demo):
    python -m mockme.judge data/transcripts/<id>.json --show-prompt
    python -m mockme.judge data/transcripts/<id>.json --judge both
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config
from .llm import LLMClient
from .session import write_json

JUDGES = ("designed", "baseline")
PROMPT_FILES = {"designed": "judge_designed.txt", "baseline": "judge_baseline.txt"}


def format_transcript(turns: list[dict]) -> str:
    """Render only question text and answers. Nothing else from the transcript."""
    blocks = []
    for i, turn in enumerate(turns, start=1):
        blocks.append(
            f"Question {i}: {turn['question_text']}\n\nCandidate: {turn['answer']}"
        )
    return "\n\n".join(blocks)


def build_messages(turns: list[dict], judge: str) -> list[dict]:
    if judge not in JUDGES:
        raise ValueError(f"unknown judge {judge!r}")
    instruction = config.load_prompt(PROMPT_FILES[judge])
    body = format_transcript(turns)
    if judge == "designed":
        return [
            {"role": "system", "content": instruction},
            {"role": "user", "content": f"Interview transcript:\n\n{body}"},
        ]
    # Baseline: a single plain line followed by the transcript, nothing else.
    return [{"role": "user", "content": f"{instruction}\n\n{body}"}]


def feedback_path(session_id: str, judge: str, out_dir: Path = config.FEEDBACK_DIR) -> Path:
    return Path(out_dir) / f"{session_id}.{judge}.json"


def judge_transcript(
    transcript: dict,
    judge: str,
    client: LLMClient,
    out_dir: Path = config.FEEDBACK_DIR,
) -> dict:
    """Run one judge over one complete transcript and save the feedback file."""
    if transcript.get("status") != "complete":
        raise ValueError(
            f"session {transcript['session_id']} is not complete "
            f"(status {transcript.get('status')!r}); refusing to judge it"
        )
    # Only the turns' question text and answers go in, never the whole transcript.
    turns = [
        {"question_text": t["question_text"], "answer": t["answer"]}
        for t in transcript["turns"]
    ]
    messages = build_messages(turns, judge)
    result = client.call(messages, config.JUDGE_TEMPERATURE, transcript["session_id"])
    feedback = {
        "session_id": transcript["session_id"],
        "judge": judge,
        "model": client.model,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "complete" if result.ok else "failed",
        "feedback_text": result.text,
    }
    if not result.ok:
        feedback["error"] = result.error
    write_json(feedback_path(transcript["session_id"], judge, out_dir), feedback)
    return feedback


def load_transcript(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a judge over a saved transcript.")
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--judge", choices=[*JUDGES, "both"], default="designed")
    parser.add_argument(
        "--show-prompt",
        action="store_true",
        help="print the exact messages that would be sent, without calling the API",
    )
    args = parser.parse_args(argv)

    transcript = load_transcript(args.transcript)
    judges = JUDGES if args.judge == "both" else (args.judge,)

    if args.show_prompt:
        turns = [
            {"question_text": t["question_text"], "answer": t["answer"]}
            for t in transcript["turns"]
        ]
        for judge in judges:
            print(f"===== Exact messages sent to the {judge} judge =====")
            for m in build_messages(turns, judge):
                print(f"\n[{m['role']}]\n{m['content']}")
            print()
        return 0

    client = LLMClient()
    exit_code = 0
    for judge in judges:
        fb = judge_transcript(transcript, judge, client)
        print(f"===== {judge} judge feedback ({fb['status']}) =====")
        print(fb["feedback_text"] or fb.get("error", ""))
        print(f"\nSaved to {feedback_path(fb['session_id'], judge).relative_to(config.ROOT)}\n")
        if fb["status"] != "complete":
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

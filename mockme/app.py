# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
"""MockMe web app: the interview screen and the results dashboard.

Usage:
    python -m mockme.app                       # http://127.0.0.1:5050
    MOCKME_FAIL_TIMES=4 python -m mockme.app   # demo: the judge's first 4 attempts fail,
                                               # the screen shows an error, Try again recovers
    MOCKME_FAIL_TIMES=2 python -m mockme.app   # demo: 2 attempts fail, retries recover on their own

Two screens only (proposal): / is the interview screen, /dashboard is the
results dashboard.

A tester's transcript, feedback and notes are saved under data/human/, which
is gitignored. An API key typed into the screen is used for that one request
and is never written to disk, logs, or any file.
"""
import json
import random
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from flask import Flask, abort, jsonify, render_template, request

from . import config
from .data import load_profiles, load_questions, select_questions
from .judge import judge_transcript
from .label import JUDGES, WEAKNESSES
from .llm import LLMClient, _openai_send
from .metrics import PROFILES, compute, compute_by_profile
from .session import new_session_id, write_json

LABELS_DIR = config.DATA_DIR / "labels"
RESULTS_DIR = config.RESULTS_DIR
HUMAN_DIR = config.DATA_DIR / "human"
HUMAN_ID = re.compile(r"^h-\d{8}-\d{6}-[0-9a-f]{6}$")
MAX_ANSWER_CHARS = 20_000
PORT = 5050  # 5000 is taken by AirPlay Receiver on macOS

JUDGE_FAILED_MESSAGE = (
    "The judge didn't respond after several tries. Your answer is saved. "
    "Press Try again to ask the judge again."
)


def default_client_factory(api_key: str | None) -> LLMClient:
    if api_key:
        # The key lives only in this closure for the length of one request.
        return LLMClient(send=lambda m, msgs, t: _openai_send(m, msgs, t, api_key=api_key))
    return LLMClient()


def load_all_labels(labels_dir: Path) -> dict[str, dict]:
    """Every labels file, keyed by batch id."""
    batches = {}
    for path in sorted(Path(labels_dir).glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        batches[data.get("batch_id", path.stem)] = data.get("labels", {})
    return batches


# AI-assisted: Claude Code, 2026-12-03. Prompt: "the app and everything needs to be fully done with all promised features and details and frontend"
def merge_labels(batches: dict[str, dict], chosen: str = "all") -> dict:
    labels = {}
    for batch_id, batch_labels in batches.items():
        if chosen in ("all", batch_id):
            labels.update(batch_labels)
    return labels


def load_batch_summaries(results_dir: Path, labels: dict[str, dict]) -> list[dict]:
    """One row per results file: how many sessions ran, finished, and were labeled."""
    rows = []
    for path in sorted(Path(results_dir).glob("b-*.json")):
        if path.name.endswith(".metrics.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        sessions = data.get("sessions", [])
        complete = [s for s in sessions if s.get("status") == "complete"]
        batch_labels = labels.get(data.get("batch_id", path.stem), {})
        labeled = sum(1 for s in complete if s["session_id"] in batch_labels)
        rows.append({
            "batch_id": data.get("batch_id", path.stem),
            "created": (data.get("created") or "")[:10],
            "model": data.get("model", ""),
            "sessions": len(sessions),
            "complete": len(complete),
            "failed": len(sessions) - len(complete),
            "labeled": labeled,
        })
    return rows


def load_session_details(results_dir: Path, labels: dict[str, dict], chosen: str) -> list[dict]:
    """Labeled sessions in the chosen batch (or all), with answer and both feedbacks."""
    questions = {q["id"]: q for q in load_questions()}
    out = []
    for path in sorted(Path(results_dir).glob("b-*.json")):
        if path.name.endswith(".metrics.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        batch_id = data.get("batch_id", path.stem)
        if chosen not in ("all", batch_id):
            continue
        batch_labels = labels.get(batch_id, {})
        for row in data.get("sessions", []):
            label = batch_labels.get(row["session_id"])
            if label is None:
                continue
            answer = ""
            tpath = config.ROOT / row.get("transcript_path", "")
            if row.get("transcript_path") and tpath.is_file():
                turns = json.loads(tpath.read_text(encoding="utf-8")).get("turns", [])
                answer = turns[0].get("answer", "") if turns else ""
            qid = (row.get("question_ids") or [""])[0]
            out.append({
                "session_id": row["session_id"],
                "batch_id": batch_id,
                "profile_id": label.get("profile_id", row.get("profile_id")),
                "question": questions.get(qid, {}).get("source", qid),
                "answer": answer,
                "feedback": {
                    "designed": row.get("designed_feedback", ""),
                    "baseline": row.get("baseline_feedback", ""),
                },
                "named": {j: label.get(j, {}).get("named", []) for j in JUDGES},
                "verified": all(label.get(j, {}).get("verified") for j in JUDGES),
            })
    return out


def human_stats(human_dir: Path) -> dict:
    """Counts only: tester answers stay on this machine and are not shown."""
    human_dir = Path(human_dir)
    answers = len(list((human_dir / "transcripts").glob("h-*.json")))
    judged = len(list((human_dir / "feedback").glob("h-*.designed.json")))
    notes_path = human_dir / "tester_notes.jsonl"
    notes = sum(1 for line in notes_path.open(encoding="utf-8") if line.strip()) if notes_path.exists() else 0
    return {"answers": answers, "judged": judged, "notes": notes}


def create_app(
    labels_dir: Path = LABELS_DIR,
    results_dir: Path = RESULTS_DIR,
    human_dir: Path = HUMAN_DIR,
    client_factory: Callable[[str | None], LLMClient] = default_client_factory,
) -> Flask:
    app = Flask(__name__)
    human_dir = Path(human_dir)
    shared = {}

    def get_client(api_key: str | None) -> LLMClient:
        # One client for the server key, so forced demo failures count across
        # requests: the first submit can fail and Try again can then succeed.
        if api_key:
            return client_factory(api_key)
        if "client" not in shared:
            shared["client"] = client_factory(None)
        return shared["client"]

    def transcript_file(session_id: str) -> Path:
        return human_dir / "transcripts" / f"{session_id}.json"

    def run_judge(transcript: dict, api_key: str | None):
        fb = judge_transcript(
            transcript, "designed", get_client(api_key), out_dir=human_dir / "feedback"
        )
        if fb["status"] == "complete":
            return jsonify(session_id=transcript["session_id"], feedback=fb["feedback_text"])
        return jsonify(session_id=transcript["session_id"], error=JUDGE_FAILED_MESSAGE), 502

    def body() -> dict:
        return request.get_json(silent=True) or {}

    @app.get("/")
    def interview():
        # AI-assisted: Claude Code, 2026-12-03. Prompt: "the app and everything needs to be fully done with all promised features and details and frontend"
        # A session's questions come from the same SESSION_MIX as simulated
        # sessions (proposal: one question at a time, with progress). ?q=<id>
        # pins a single question, for demos and tests.
        questions = load_questions()
        wanted = next((q for q in questions if q["id"] == request.args.get("q")), None)
        seed = random.randrange(2**32)
        session_questions = [wanted] if wanted else select_questions(questions, random.Random(seed))
        overall = compute(merge_labels(load_all_labels(labels_dir)))["designed"]
        return render_template(
            "interview.html", question=session_questions[0], questions=session_questions,
            seed=None if wanted else seed, accuracy=overall, active="interview", minutes=30,
        )

    @app.post("/api/answer")
    def answer():
        data = body()
        # Either the whole session's answers, sent after the last question, or
        # a single {question_id, answer} pair.
        raw_turns = data.get("turns")
        if not isinstance(raw_turns, list) or not raw_turns:
            raw_turns = [{"question_id": data.get("question_id"), "answer": data.get("answer")}]
        by_id = {q["id"]: q for q in load_questions()}
        turns = []
        for t in raw_turns:
            if not isinstance(t, dict):
                return jsonify(error="Unknown question."), 400
            text = (t.get("answer") or "").strip() if isinstance(t.get("answer"), str) else ""
            if not text:
                return jsonify(error="Write an answer before submitting."), 400
            if len(text) > MAX_ANSWER_CHARS:
                return jsonify(error=f"Answers are limited to {MAX_ANSWER_CHARS} characters."), 400
            question = by_id.get(t.get("question_id"))
            if question is None:
                return jsonify(error="Unknown question."), 400
            turns.append({"question_id": question["id"], "question_text": question["text"], "answer": text})

        session_id = "h" + new_session_id()[1:]
        transcript = {
            "session_id": session_id,
            "profile_id": "human",
            "source": "interview_screen",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "seed": data.get("seed") if isinstance(data.get("seed"), int) else None,
            "status": "complete",
            "turns": turns,
        }
        # Saved before the judge runs, so a judge failure never loses the answer.
        write_json(transcript_file(session_id), transcript)
        return run_judge(transcript, (data.get("api_key") or "").strip() or None)

    @app.post("/api/retry/<session_id>")
    def retry(session_id):
        if not HUMAN_ID.match(session_id) or not transcript_file(session_id).exists():
            abort(404)
        transcript = json.loads(transcript_file(session_id).read_text(encoding="utf-8"))
        return run_judge(transcript, (body().get("api_key") or "").strip() or None)

    @app.post("/api/notes/<session_id>")
    def notes(session_id):
        if not HUMAN_ID.match(session_id) or not transcript_file(session_id).exists():
            abort(404)
        text = (body().get("notes") or "").strip()
        if not text:
            return jsonify(error="Notes are empty."), 400
        human_dir.mkdir(parents=True, exist_ok=True)
        entry = {
            "session_id": session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "notes": text[:MAX_ANSWER_CHARS],
        }
        with (human_dir / "tester_notes.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
        return jsonify(saved=True)

    @app.get("/dashboard")
    def dashboard():
        batches = load_all_labels(labels_dir)
        chosen = request.args.get("batch", "all")
        if chosen != "all" and chosen not in batches:
            abort(404)
        labels = merge_labels(batches, chosen)
        profiles = load_profiles()
        return render_template(
            "dashboard.html",
            active="dashboard",
            batches=list(batches),
            chosen=chosen,
            sessions=len(labels),
            overall=compute(labels),
            by_profile=compute_by_profile(labels),
            profile_names={p: profiles[p]["name"] for p in PROFILES if p in profiles},
            judges=JUDGES,
            weaknesses=WEAKNESSES,
            batch_rows=load_batch_summaries(results_dir, batches),
            session_rows=load_session_details(results_dir, batches, chosen),
            human=human_stats(human_dir),
        )

    return app


def main() -> None:
    create_app().run(host="127.0.0.1", port=PORT, debug=False)


if __name__ == "__main__":
    main()

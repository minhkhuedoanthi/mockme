# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
import json

import pytest
from conftest import FakeSend, TransientError

from mockme.app import create_app
from mockme.llm import LLMClient
from test_metrics import LABELS

SECRET = "sk-test-NEVER-WRITE-THIS-1234"


@pytest.fixture
def env(tmp_path):
    labels_dir = tmp_path / "labels"
    labels_dir.mkdir()
    (labels_dir / "b-test.json").write_text(json.dumps({"batch_id": "b-test", "labels": LABELS}))
    results_dir = tmp_path / "results"
    results_dir.mkdir()
    rows = [{"session_id": sid, "profile_id": e["profile_id"], "status": "complete",
             "question_ids": ["q10"], "transcript_path": "",
             "designed_feedback": f"**Designed** note for {sid}", "baseline_feedback": f"Baseline note for {sid}"}
            for sid, e in LABELS.items()]
    (results_dir / "b-test.json").write_text(json.dumps(
        {"batch_id": "b-test", "model": "gpt-4o", "created": "2026-11-06T00:00:00", "sessions": rows}))
    (results_dir / "b-unlabeled.json").write_text(json.dumps(
        {"batch_id": "b-unlabeled", "model": "gpt-4o", "created": "2026-11-12T00:00:00",
         "sessions": [{"session_id": "s9", "profile_id": "control", "status": "complete"},
                      {"session_id": "s10", "profile_id": "rambling", "status": "failed"}]}))
    send = FakeSend()
    keys_seen = []

    def factory(api_key):
        keys_seen.append(api_key)
        return LLMClient(model="test-model", send=send, transient_errors=(TransientError,),
                         sleep=lambda s: None, clock=lambda: 0.0,
                         failures_path=tmp_path / "failures.jsonl", min_delay=0.0,
                         log=lambda m: None, fail_times=0)

    app = create_app(labels_dir=labels_dir, results_dir=results_dir, human_dir=tmp_path / "human", client_factory=factory)
    app.config["TESTING"] = True
    return app.test_client(), send, tmp_path, keys_seen


def test_interview_screen_shows_a_question(env):
    client, *_ = env
    page = client.get("/?q=q10").get_data(as_text=True)
    assert 'data-id="q10"' in page and "Submit answer" in page


def test_answer_gets_feedback_and_is_saved_under_human(env):
    client, send, tmp, _ = env
    res = client.post("/api/answer", json={"question_id": "q10", "answer": "Use BFS from each land cell."})
    assert res.status_code == 200
    data = res.get_json()
    assert data["feedback"] == "canned answer 1"
    saved = json.loads((tmp / "human" / "transcripts" / f"{data['session_id']}.json").read_text())
    assert saved["turns"][0]["answer"] == "Use BFS from each land cell."
    assert (tmp / "human" / "feedback" / f"{data['session_id']}.designed.json").exists()
    sent = json.dumps(send.calls[0]["messages"])
    assert "BFS" in sent and "human" not in sent  # judge sees the answer, not the profile


def test_empty_answer_is_rejected(env):
    client, send, *_ = env
    assert client.post("/api/answer", json={"question_id": "q10", "answer": "  "}).status_code == 400
    assert send.calls == []


def test_judge_failure_shows_error_then_retry_recovers(env):
    client, send, tmp, _ = env
    send.script = [TransientError("timeout")] * 4
    res = client.post("/api/answer", json={"question_id": "q10", "answer": "my answer"})
    assert res.status_code == 502
    data = res.get_json()
    assert "Try again" in data["error"] and "feedback" not in data
    # The answer survived the failure, so retry only reruns the judge.
    res2 = client.post(f"/api/retry/{data['session_id']}", json={})
    assert res2.status_code == 200 and res2.get_json()["feedback"]


def test_api_key_is_used_but_never_written(env):
    client, send, tmp, keys_seen = env
    send.script = [TransientError("x")] * 4  # also exercise the failure path
    sid = client.post("/api/answer", json={"question_id": "q10", "answer": "a",
                                           "api_key": SECRET}).get_json()["session_id"]
    client.post(f"/api/retry/{sid}", json={"api_key": SECRET})
    client.post(f"/api/notes/{sid}", json={"notes": "fine"})
    assert SECRET in keys_seen
    for path in tmp.rglob("*"):
        if path.is_file():
            assert SECRET not in path.read_text(errors="ignore"), path


def test_retry_and_notes_reject_bad_ids(env):
    client, *_ = env
    assert client.post("/api/retry/..%2F..%2Fetc", json={}).status_code == 404
    assert client.post("/api/retry/h-20260101-000000-abcdef", json={}).status_code == 404
    assert client.post("/api/notes/not-an-id", json={"notes": "x"}).status_code == 404


def test_notes_are_saved(env):
    client, send, tmp, _ = env
    sid = client.post("/api/answer", json={"question_id": "q10", "answer": "a"}).get_json()["session_id"]
    assert client.post(f"/api/notes/{sid}", json={"notes": "Font too small"}).status_code == 200
    line = json.loads((tmp / "human" / "tester_notes.jsonl").read_text().strip())
    assert line["session_id"] == sid and line["notes"] == "Font too small"


def test_dashboard_shows_overall_and_per_profile(env):
    client, *_ = env
    page = client.get("/dashboard").get_data(as_text=True)
    assert "4 sessions labeled" in page
    assert "Rambles without committing" in page and "No planted weakness (control)" in page
    assert "Small sample" in page
    assert "haven&#39;t been checked by hand" in page or "haven't been checked by hand" in page
    assert client.get("/dashboard?batch=b-test").status_code == 200
    assert client.get("/dashboard?batch=nope").status_code == 404


# AI-assisted: Claude Code, 2026-12-03. Prompt: "the app and everything needs to be fully done with all promised features and details and frontend"
def test_interview_page_states_it_is_a_practice_tool_with_measured_accuracy(env):
    client, *_ = env
    page = " ".join(client.get("/").get_data(as_text=True).split())
    assert "practice tool, not a real interview" in page
    assert "in 2 of 3 sessions" in page  # designed hits / weakness sessions from LABELS
    assert "sent to OpenAI" in page  # testers are told where their answers go
    assert "Question 1 of 1" in page  # progress indicator, one question per SESSION_MIX


def test_whole_session_is_sent_as_turns_in_order(env):
    client, send, tmp, _ = env
    res = client.post("/api/answer", json={"seed": 7, "turns": [
        {"question_id": "q01", "answer": "Hash map of seen values."},
        {"question_id": "q10", "answer": "BFS from each land cell."}]})
    assert res.status_code == 200
    saved = json.loads((tmp / "human" / "transcripts" / f"{res.get_json()['session_id']}.json").read_text())
    assert [t["question_id"] for t in saved["turns"]] == ["q01", "q10"]
    assert saved["seed"] == 7
    sent = json.dumps(send.calls[0]["messages"])
    assert sent.index("Hash map") < sent.index("BFS")


def test_session_with_an_empty_or_unknown_turn_is_rejected(env):
    client, send, *_ = env
    assert client.post("/api/answer", json={"turns": [
        {"question_id": "q01", "answer": "ok"}, {"question_id": "q10", "answer": " "}]}).status_code == 400
    assert client.post("/api/answer", json={"turns": [
        {"question_id": "nope", "answer": "ok"}]}).status_code == 400
    assert client.post("/api/answer", json={"turns": ["junk"]}).status_code == 400
    assert send.calls == []


def test_dashboard_explains_rates_and_lists_sessions_and_batches(env):
    client, *_ = env
    page = client.get("/dashboard").get_data(as_text=True)
    assert "What these numbers mean" in page and "Lower is better" in page
    assert "All profiles" in page  # judge x profile table
    assert "**Designed** note for s1" in page and "Baseline note for s4" in page  # side by side
    assert "b-unlabeled" in page and "python -m mockme.label b-unlabeled" in page
    assert "4/4 labeled" in page
    assert "5</div>" in page  # simulated sessions tile: 4 + 1 complete


def test_dashboard_tester_tile_counts_without_showing_answers(env):
    client, send, tmp, _ = env
    client.post("/api/answer", json={"question_id": "q10", "answer": "PRIVATE-ANSWER-TEXT"})
    page = client.get("/dashboard").get_data(as_text=True)
    assert "1 with feedback" in page
    assert "PRIVATE-ANSWER-TEXT" not in page

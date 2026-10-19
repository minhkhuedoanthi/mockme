# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
import json

from conftest import FakeSend

from mockme import config
from mockme.data import get_profile
from mockme.session import run_session

QUESTIONS = [
    {"id": "q01", "type": "behavioral", "text": "First question?"},
    {"id": "q02", "type": "technical", "text": "Second question?"},
    {"id": "q03", "type": "technical", "text": "Third question?"},
]


def test_transcript_assembled_and_written(make_client, tmp_path):
    client = make_client(FakeSend(["a1", "a2", "a3"]))
    t = run_session("rambling", client, questions=QUESTIONS, out_dir=tmp_path)
    assert t["status"] == "complete"
    assert t["profile_id"] == "rambling" and t["model"] == "test-model"
    assert [turn["answer"] for turn in t["turns"]] == ["a1", "a2", "a3"]
    assert [turn["question_id"] for turn in t["turns"]] == ["q01", "q02", "q03"]
    saved = json.loads((tmp_path / f"{t['session_id']}.json").read_text())
    assert saved == t
    for key in ("session_id", "profile_id", "model", "timestamp", "turns"):
        assert key in saved


def test_simulator_sees_profile_instruction_and_prior_turns(make_client, tmp_path):
    send = FakeSend(["a1", "a2", "a3"])
    run_session("rambling", make_client(send), questions=QUESTIONS, out_dir=tmp_path)
    instruction = get_profile("rambling")["instruction"]
    first, last = send.calls[0]["messages"], send.calls[2]["messages"]
    assert instruction in first[0]["content"]
    assert first[-1]["content"] == "First question?"
    # Third call includes both earlier question/answer pairs, then the new question.
    assert [m["content"] for m in last[1:]] == [
        "First question?", "a1", "Second question?", "a2", "Third question?"
    ]
    assert send.calls[0]["temperature"] == config.SIMULATOR_TEMPERATURE


def test_failure_mid_session_saves_partial_transcript(make_client, tmp_path):
    send = FakeSend(["a1", ValueError("boom")])
    t = run_session("control", make_client(send), questions=QUESTIONS, out_dir=tmp_path)
    assert t["status"] == "failed"
    assert len(t["turns"]) == 1
    assert "q02" in t["error"] and "boom" in t["error"]
    assert (tmp_path / f"{t['session_id']}.json").exists()


def test_session_id_does_not_reveal_profile(make_client, tmp_path):
    t = run_session("no_assumptions", make_client(), questions=QUESTIONS, out_dir=tmp_path)
    assert "no_assumptions" not in t["session_id"]


# AI-assisted: Claude Code, 2026-10-18. Prompt: "one interview should only take 30 minute ish"
def test_default_session_draws_one_question_and_records_seed(make_client, tmp_path):
    t = run_session("control", make_client(), out_dir=tmp_path)
    assert len(t["turns"]) == 1 and t["status"] == "complete"
    again = run_session("control", make_client(), out_dir=tmp_path, seed=t["seed"])
    assert [x["question_id"] for x in again["turns"]] == [x["question_id"] for x in t["turns"]]

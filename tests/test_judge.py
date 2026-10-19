# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
import json

import pytest
from conftest import FakeSend

from mockme import config
from mockme.data import load_profiles
from mockme.judge import build_messages, judge_transcript
from mockme.session import run_session

QUESTIONS = [
    {"id": "q01", "type": "behavioral", "text": "First question?"},
    {"id": "q02", "type": "technical", "text": "Second question?"},
]


def _all_text(messages):
    return "\n".join(m["content"] for m in messages)


@pytest.mark.parametrize("profile_id", list(load_profiles()))
@pytest.mark.parametrize("judge", ["designed", "baseline"])
def test_judge_never_receives_the_profile(make_client, tmp_path, profile_id, judge):
    transcript = run_session(
        profile_id, make_client(FakeSend(["ans one", "ans two"])),
        questions=QUESTIONS, out_dir=tmp_path / "t",
    )
    send = FakeSend(["feedback"])
    judge_transcript(transcript, judge, make_client(send), out_dir=tmp_path / "f")
    sent = _all_text(send.calls[0]["messages"])

    profile = load_profiles()[profile_id]
    for field in ("id", "name", "description", "instruction"):
        assert profile[field] not in sent, f"profile {field} leaked to judge"
    assert transcript["session_id"] not in sent
    assert "profile" not in sent.lower()
    assert "ans one" in sent and "Second question?" in sent


def test_judge_does_not_see_any_profile_list():
    """The designed judge must not be given the menu of possible weaknesses."""
    sent = _all_text(build_messages([{"question_text": "Q?", "answer": "A."}], "designed"))
    for profile in load_profiles().values():
        assert profile["name"] not in sent
        assert profile["description"] not in sent


def test_baseline_is_a_single_line_plus_transcript():
    messages = build_messages([{"question_text": "Q?", "answer": "A."}], "baseline")
    assert len(messages) == 1 and messages[0]["role"] == "user"
    first_line = messages[0]["content"].split("\n")[0]
    assert first_line == config.load_prompt("judge_baseline.txt")


def test_feedback_file_written(make_client, tmp_path):
    transcript = run_session("control", make_client(), questions=QUESTIONS, out_dir=tmp_path)
    send = FakeSend(["Work on X."])
    fb = judge_transcript(transcript, "designed", make_client(send), out_dir=tmp_path)
    saved = json.loads((tmp_path / f"{transcript['session_id']}.designed.json").read_text())
    assert saved == fb
    assert fb["feedback_text"] == "Work on X." and fb["judge"] == "designed"
    assert send.calls[0]["temperature"] == config.JUDGE_TEMPERATURE


def test_refuses_incomplete_transcript(make_client):
    with pytest.raises(ValueError):
        judge_transcript(
            {"session_id": "s", "status": "failed", "turns": []}, "designed", make_client()
        )

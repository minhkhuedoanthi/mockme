# AI-assisted: Claude Code, 2026-11-06. Prompt: pasted Checkpoint 3 plan, see AI_CITATIONS.md
import json
from collections import Counter

import pytest
from conftest import FakeSend

from mockme import batch as batch_module
from mockme.batch import plan_batch, results_path, run_batch
from mockme.data import load_profiles

CALLS_PER_SESSION = 3  # one simulator call, two judges


@pytest.fixture
def run(tmp_path):
    def _run(plan, client):
        return run_batch(
            plan, client,
            results_dir=tmp_path / "r", transcripts_dir=tmp_path / "t",
            feedback_dir=tmp_path / "f", log=lambda msg: None,
        )

    return _run


def _saved(plan, tmp_path):
    return json.loads(results_path(plan["batch_id"], tmp_path / "r").read_text())


def test_sessions_spread_evenly_when_count_does_not_divide():
    counts = Counter(r["profile_id"] for r in plan_batch(5, 0, "m")["sessions"])
    assert set(counts) == set(load_profiles())
    assert sorted(counts.values()) == [1, 1, 1, 2]


def test_profiles_in_a_round_share_a_seed():
    rows = plan_batch(8, 100, "m")["sessions"]
    assert [r["seed"] for r in rows] == [100] * 4 + [101] * 4


def test_batch_writes_one_row_per_session_to_one_file(make_client, run, tmp_path):
    plan = plan_batch(4, 7, "test-model")
    run(plan, make_client())
    saved = _saved(plan, tmp_path)
    assert len(list((tmp_path / "r").iterdir())) == 1
    assert [r["profile_id"] for r in saved["sessions"]] == list(load_profiles())
    for row in saved["sessions"]:
        assert row["status"] == "complete"
        assert row["designed_feedback"] and row["baseline_feedback"]
        assert row["transcript_path"].endswith(f"{row['session_id']}.json")
        assert len(row["question_ids"]) == 1


def test_failed_session_is_recorded_and_the_batch_continues(make_client, run, tmp_path):
    send = FakeSend([ValueError("boom")])
    plan = plan_batch(4, 7, "test-model")
    run(plan, make_client(send))
    rows = _saved(plan, tmp_path)["sessions"]
    assert rows[0]["status"] == "failed" and "boom" in rows[0]["error"]
    assert rows[0]["designed_feedback"] is None
    assert [r["status"] for r in rows[1:]] == ["complete"] * 3
    assert len(send.calls) == 1 + 3 * CALLS_PER_SESSION


def test_resume_after_interrupt_redoes_nothing_finished(make_client, run, tmp_path):
    # Interrupted on session 2's designed judge: session 1 and session 2's
    # transcript are already on disk.
    interrupted = FakeSend(["a", "d", "b", "a2", KeyboardInterrupt()])
    plan = plan_batch(4, 7, "test-model")
    with pytest.raises(KeyboardInterrupt):
        run(plan, make_client(interrupted))

    saved = _saved(plan, tmp_path)
    assert saved["sessions"][0]["status"] == "complete"
    assert saved["sessions"][1]["status"] == "pending"

    resumed = FakeSend()
    run(saved, make_client(resumed))
    final = _saved(plan, tmp_path)
    assert [r["status"] for r in final["sessions"]] == ["complete"] * 4
    assert final["sessions"][0]["designed_feedback"] == "d"
    # Session 2 needs two judges; sessions 3 and 4 need everything.
    assert len(resumed.calls) == 2 + 2 * CALLS_PER_SESSION


def test_resume_retries_only_the_judge_that_failed(make_client, run, tmp_path):
    plan = plan_batch(1, 7, "test-model")
    run(plan, make_client(FakeSend(["answer", "designed text", ValueError("boom")])))
    saved = _saved(plan, tmp_path)
    assert saved["sessions"][0]["status"] == "failed"

    retry = FakeSend(["baseline text"])
    run(saved, make_client(retry))
    row = _saved(plan, tmp_path)["sessions"][0]
    assert len(retry.calls) == 1
    assert row["status"] == "complete" and "error" not in row
    assert row["designed_feedback"] == "designed text"
    assert row["baseline_feedback"] == "baseline text"


def test_resume_on_a_finished_batch_makes_no_calls(make_client, run, tmp_path):
    plan = plan_batch(4, 7, "test-model")
    run(plan, make_client())
    send = FakeSend()
    run(_saved(plan, tmp_path), make_client(send))
    assert send.calls == []


def test_batch_refuses_a_different_model(make_client, run):
    with pytest.raises(ValueError, match="mixing models"):
        run(plan_batch(1, 7, "other-model"), make_client())


def test_judges_never_receive_the_profile_in_a_batch(make_client, run):
    send = FakeSend()
    run(plan_batch(4, 7, "test-model"), make_client(send))
    profiles = load_profiles().values()
    judge_calls = [c for i, c in enumerate(send.calls) if i % CALLS_PER_SESSION != 0]
    assert len(judge_calls) == 8
    for call in judge_calls:
        text = "\n".join(m["content"] for m in call["messages"])
        for profile in profiles:
            assert profile["instruction"] not in text
            assert profile["id"] not in text


def test_sessions_must_be_positive(capsys):
    with pytest.raises(SystemExit):
        batch_module.main(["--sessions", "0"])
    assert "at least 1" in capsys.readouterr().err

# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
import json

from conftest import FakeSend, TransientError


def test_success_first_try(make_client):
    client = make_client(FakeSend(["hello"]))
    result = client.call([], 0.5, "s1")
    assert result.ok and result.text == "hello"
    assert client.sleeps == []


def test_retries_with_exponential_backoff_then_succeeds(make_client):
    send = FakeSend([TransientError("a"), TransientError("b"), "ok"])
    client = make_client(send)
    result = client.call([], 0.5, "s1")
    assert result.ok and result.text == "ok"
    assert client.sleeps == [2.0, 4.0]
    assert len(send.calls) == 3


def test_gives_up_after_four_attempts_and_records_failure(make_client, tmp_path):
    send = FakeSend([TransientError(str(i)) for i in range(4)])
    client = make_client(send)
    result = client.call([], 0.5, "s-fail")
    assert not result.ok
    assert len(send.calls) == 4
    assert client.sleeps == [2.0, 4.0, 8.0]
    entry = json.loads((tmp_path / "failures.jsonl").read_text().strip())
    assert entry["session_id"] == "s-fail" and entry["attempts"] == 4


def test_non_transient_failure_is_not_retried(make_client, tmp_path):
    send = FakeSend([ValueError("bad request")])
    client = make_client(send)
    result = client.call([], 0.5, "s2")
    assert not result.ok and "bad request" in result.error
    assert len(send.calls) == 1
    assert (tmp_path / "failures.jsonl").exists()


def test_min_delay_between_calls(tmp_path):
    from mockme.llm import LLMClient

    now = [100.0]
    sleeps = []
    client = LLMClient(
        model="m",
        send=FakeSend(),
        transient_errors=(TransientError,),
        sleep=lambda s: (sleeps.append(s), now.__setitem__(0, now[0] + s)),
        clock=lambda: now[0],
        failures_path=tmp_path / "f.jsonl",
        min_delay=0.5,
        log=lambda m: None,
    )
    client.call([], 0.1, "s")
    now[0] += 0.2
    client.call([], 0.1, "s")
    assert len(sleeps) == 1 and abs(sleeps[0] - 0.3) < 1e-9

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


# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
from types import SimpleNamespace

import pytest

from mockme.llm import LLMClient, MalformedResponse


def _client(tmp_path, send, **kw):
    sleeps = []
    c = LLMClient(model="m", send=send, transient_errors=(TransientError,), sleep=sleeps.append,
                  clock=lambda: 0.0, failures_path=tmp_path / "f.jsonl", min_delay=0.0,
                  log=lambda m: None, **kw)
    c.sleeps = sleeps
    return c


def test_malformed_response_is_retried(tmp_path):
    send = FakeSend([MalformedResponse("empty"), "ok"])
    c = _client(tmp_path, send, fail_times=0)
    result = c.call([], 0.5, "s")
    assert result.ok and result.text == "ok" and c.sleeps == [2.0]


def test_malformed_every_time_gives_up_and_records(tmp_path):
    send = FakeSend([MalformedResponse("empty")] * 4)
    c = _client(tmp_path, send, fail_times=0)
    result = c.call([], 0.5, "s-bad")
    assert not result.ok and "MalformedResponse" in result.error
    assert json.loads((tmp_path / "f.jsonl").read_text())["session_id"] == "s-bad"


def test_forced_failures_then_recovery(tmp_path):
    send = FakeSend(["real reply"])
    c = _client(tmp_path, send, fail_at=1, fail_times=2)
    result = c.call([], 0.5, "s")
    assert result.ok and result.text == "real reply"
    assert c.sleeps == [2.0, 4.0]
    assert len(send.calls) == 1  # the forced attempts never reach the API


def test_forced_failure_mid_session(tmp_path):
    send = FakeSend(["first", "second"])
    c = _client(tmp_path, send, fail_at=2, fail_times=1, fail_kind="malformed")
    assert c.call([], 0.5, "s").text == "first" and c.sleeps == []
    assert c.call([], 0.5, "s").text == "second" and c.sleeps == [2.0]


def test_forced_failures_count_across_calls(tmp_path):
    # Four forced failures use up the first call; the next call goes through.
    c = _client(tmp_path, FakeSend(["ok"]), fail_at=1, fail_times=4)
    assert not c.call([], 0.5, "s").ok
    assert c.call([], 0.5, "s").ok


def _fake_openai(monkeypatch, choice):
    import openai

    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            self.chat = SimpleNamespace(completions=SimpleNamespace(
                create=lambda **kw: SimpleNamespace(choices=[choice] if choice else [])))
    monkeypatch.setattr(openai, "OpenAI", FakeOpenAI)


@pytest.mark.parametrize("choice", [
    None,
    SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content="  ", refusal=None)),
    SimpleNamespace(finish_reason="length", message=SimpleNamespace(content="half an answ", refusal=None)),
    SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content=None, refusal="I can't help")),
])
def test_openai_send_flags_malformed_replies(monkeypatch, choice):
    from mockme.llm import _openai_send
    _fake_openai(monkeypatch, choice)
    with pytest.raises(MalformedResponse):
        _openai_send("m", [], 0.5)


def test_openai_send_returns_good_reply(monkeypatch):
    from mockme.llm import _openai_send
    _fake_openai(monkeypatch, SimpleNamespace(
        finish_reason="stop", message=SimpleNamespace(content=" fine ", refusal=None)))
    assert _openai_send("m", [], 0.5) == "fine"

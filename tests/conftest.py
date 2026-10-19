# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Shared test helpers. No test ever touches the network or spends money."""
import pytest

from mockme.llm import LLMClient


class TransientError(Exception):
    pass


class FakeSend:
    """Stands in for the real API call. Replies are canned or scripted."""

    def __init__(self, script=None):
        self.script = list(script or [])
        self.calls = []

    def __call__(self, model, messages, temperature):
        self.calls.append({"model": model, "messages": messages, "temperature": temperature})
        if self.script:
            item = self.script.pop(0)
            if isinstance(item, BaseException):
                raise item
            return item
        return f"canned answer {len(self.calls)}"


@pytest.fixture
def make_client(tmp_path):
    def _make(send=None):
        sleeps = []
        client = LLMClient(
            model="test-model",
            send=send or FakeSend(),
            transient_errors=(TransientError,),
            sleep=sleeps.append,
            clock=lambda: 1000.0,
            failures_path=tmp_path / "failures.jsonl",
            min_delay=0.0,
            log=lambda msg: None,
        )
        client.sleeps = sleeps
        return client

    return _make

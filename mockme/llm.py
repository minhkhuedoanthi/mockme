# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""The single wrapper every model call goes through.

Behavior (proposal, Technical Details > Reliability):
- Retries transient failures with exponential backoff: wait 2s, 4s, 8s,
  for at most 4 attempts in total.
- Enforces a minimum delay between calls to stay inside rate limits.
- On a non-transient failure, or when retries run out, records the error
  against the session id and returns a failure result instead of raising.
"""
import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from . import config

MAX_ATTEMPTS = 4
INITIAL_BACKOFF_SECONDS = 2.0
MIN_DELAY_SECONDS = 0.5


@dataclass
class LLMResult:
    ok: bool
    text: str = ""
    error: str = ""


def _transient_error_types() -> tuple[type[BaseException], ...]:
    import openai

    return (
        openai.APIConnectionError,  # includes APITimeoutError
        openai.RateLimitError,
        openai.InternalServerError,
    )


def _openai_send(model: str, messages: list[dict], temperature: float) -> str:
    """Make one real API call. The key is read from the environment only."""
    import openai
    from dotenv import load_dotenv

    load_dotenv(config.ROOT / ".env")
    client = openai.OpenAI(timeout=60.0, max_retries=0)  # retries are ours
    response = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature
    )
    content = response.choices[0].message.content
    if not content or not content.strip():
        raise ValueError("model returned an empty response")
    return content.strip()


class LLMClient:
    def __init__(
        self,
        model: str = config.MODEL,
        send: Callable[[str, list[dict], float], str] | None = None,
        transient_errors: tuple[type[BaseException], ...] | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
        failures_path: Path = config.FAILURES_PATH,
        min_delay: float = MIN_DELAY_SECONDS,
        log: Callable[[str], None] | None = None,
    ):
        self.model = model
        self._send = send or _openai_send
        self._transient = (
            transient_errors if transient_errors is not None else _transient_error_types()
        )
        self._sleep = sleep
        self._clock = clock
        self._failures_path = Path(failures_path)
        self._min_delay = min_delay
        self._last_call: float | None = None
        self._log = log or (lambda msg: print(msg, file=sys.stderr, flush=True))

    def _wait_for_rate_limit(self) -> None:
        if self._last_call is not None:
            elapsed = self._clock() - self._last_call
            if elapsed < self._min_delay:
                self._sleep(self._min_delay - elapsed)
        self._last_call = self._clock()

    def _record_failure(self, session_id: str, error: str, attempts: int) -> None:
        self._failures_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "session_id": session_id,
            "model": self.model,
            "attempts": attempts,
            "error": error,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        with self._failures_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def call(self, messages: list[dict], temperature: float, session_id: str) -> LLMResult:
        backoff = INITIAL_BACKOFF_SECONDS
        for attempt in range(1, MAX_ATTEMPTS + 1):
            self._wait_for_rate_limit()
            try:
                text = self._send(self.model, messages, temperature)
                return LLMResult(ok=True, text=text)
            except self._transient as exc:
                error = f"{type(exc).__name__}: {exc}"
                if attempt == MAX_ATTEMPTS:
                    self._log(f"[llm] attempt {attempt}/{MAX_ATTEMPTS} failed ({error}); giving up")
                    self._record_failure(session_id, error, attempt)
                    return LLMResult(ok=False, error=error)
                self._log(
                    f"[llm] attempt {attempt}/{MAX_ATTEMPTS} failed ({error}); "
                    f"retrying in {backoff:.0f}s"
                )
                self._sleep(backoff)
                backoff *= 2
            except Exception as exc:  # non-transient: record and stop
                error = f"{type(exc).__name__}: {exc}"
                self._log(f"[llm] non-transient failure ({error}); not retrying")
                self._record_failure(session_id, error, attempt)
                return LLMResult(ok=False, error=error)
        raise AssertionError("unreachable")

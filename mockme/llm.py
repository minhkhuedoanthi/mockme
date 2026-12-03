# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""The single wrapper every model call goes through.

Behavior (proposal, Technical Details > Reliability):
- Retries transient failures with exponential backoff: wait 2s, 4s, 8s,
  for at most 4 attempts in total.
- Enforces a minimum delay between calls to stay inside rate limits.
- On a non-transient failure, or when retries run out, records the error
  against the session id and returns a failure result instead of raising.
- A malformed reply (empty, cut off at the token limit, or a refusal) is
  retried like a transient failure.
- For the Checkpoint 4 demo, failures can be forced with environment
  variables: MOCKME_FAIL_TIMES=n makes n attempts in a row fail, starting at
  attempt MOCKME_FAIL_AT (default 1, counted across the whole process).
  MOCKME_FAIL_KIND is "timeout" (default) or "malformed".
"""
import json
import os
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


# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
class MalformedResponse(Exception):
    """The API answered, but the reply can't be used: empty, cut off at the
    token limit, or a refusal. Retried like a transient error."""


class SimulatedFailure(Exception):
    """A failure forced on purpose for the demo. Retried like a timeout."""


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def _transient_error_types() -> tuple[type[BaseException], ...]:
    import openai

    return (
        openai.APIConnectionError,  # includes APITimeoutError
        openai.RateLimitError,
        openai.InternalServerError,
    )


# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
def _openai_send(
    model: str, messages: list[dict], temperature: float, api_key: str | None = None
) -> str:
    """Make one real API call. The key comes from the caller (a user's own key,
    held in memory for one request) or from .env. It is never written anywhere."""
    import openai
    from dotenv import load_dotenv

    load_dotenv(config.ROOT / ".env")
    client = openai.OpenAI(api_key=api_key, timeout=60.0, max_retries=0)  # retries are ours
    response = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature
    )
    if not response.choices:
        raise MalformedResponse("response had no choices")
    choice = response.choices[0]
    refusal = getattr(choice.message, "refusal", None)
    if refusal:
        raise MalformedResponse(f"model refused: {refusal[:120]}")
    if choice.finish_reason == "length":
        raise MalformedResponse("reply was cut off at the token limit")
    content = choice.message.content
    if not content or not content.strip():
        raise MalformedResponse("model returned an empty response")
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
        fail_at: int | None = None,
        fail_times: int | None = None,
        fail_kind: str | None = None,
    ):
        self.model = model
        self._send = send or _openai_send
        base = transient_errors if transient_errors is not None else _transient_error_types()
        # AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
        # Malformed replies and forced demo failures are always retried.
        self._transient = tuple(base) + (MalformedResponse, SimulatedFailure)
        self._fail_at = fail_at if fail_at is not None else _env_int("MOCKME_FAIL_AT", 1)
        self._fail_times = (
            fail_times if fail_times is not None else _env_int("MOCKME_FAIL_TIMES", 0)
        )
        self._fail_kind = fail_kind or os.environ.get("MOCKME_FAIL_KIND", "timeout")
        self._attempts_made = 0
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

    # AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
    def _maybe_force_failure(self) -> None:
        """Fail on purpose when the demo environment variables say so."""
        self._attempts_made += 1
        n = self._attempts_made
        if self._fail_at <= n < self._fail_at + self._fail_times:
            if self._fail_kind == "malformed":
                raise MalformedResponse("forced empty response (demo)")
            raise SimulatedFailure("forced timeout (demo)")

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
                self._maybe_force_failure()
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

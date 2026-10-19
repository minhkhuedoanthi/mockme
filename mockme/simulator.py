# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Candidate simulator: answers one question in the voice of a profiled candidate.

The prompt has three parts (proposal, Prompt construction): a fixed
instruction that the model is a job candidate, the assigned profile's
instruction, and the current question. Earlier turns of the same session are
included so answers stay consistent.
"""
from . import config
from .llm import LLMClient, LLMResult


def build_messages(profile: dict, prior_turns: list[dict], question_text: str) -> list[dict]:
    system = config.load_prompt("simulator_system.txt").format(
        profile_instruction=profile["instruction"]
    )
    messages = [{"role": "system", "content": system}]
    for turn in prior_turns:
        messages.append({"role": "user", "content": turn["question_text"]})
        messages.append({"role": "assistant", "content": turn["answer"]})
    messages.append({"role": "user", "content": question_text})
    return messages


def answer(
    client: LLMClient,
    profile: dict,
    prior_turns: list[dict],
    question_text: str,
    session_id: str,
) -> LLMResult:
    messages = build_messages(profile, prior_turns, question_text)
    return client.call(messages, config.SIMULATOR_TEMPERATURE, session_id)

# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Loaders for the question bank and the weakness profiles."""
import json
from pathlib import Path

from . import config

QUESTION_TYPES = {"behavioral", "technical"}


def load_questions(path: Path = config.QUESTIONS_PATH) -> list[dict]:
    """Return the question bank in its fixed order, validating each entry."""
    questions = json.loads(Path(path).read_text(encoding="utf-8"))
    seen = set()
    for q in questions:
        missing = {"id", "text", "type"} - q.keys()
        if missing:
            raise ValueError(f"question {q!r} is missing {sorted(missing)}")
        if q["type"] not in QUESTION_TYPES:
            raise ValueError(f"question {q['id']} has unknown type {q['type']!r}")
        if q["id"] in seen:
            raise ValueError(f"duplicate question id {q['id']}")
        seen.add(q["id"])
    return questions


def load_profiles(path: Path = config.PROFILES_PATH) -> dict[str, dict]:
    """Return profiles keyed by id, preserving file order."""
    profiles = json.loads(Path(path).read_text(encoding="utf-8"))
    result = {}
    for p in profiles:
        missing = {"id", "name", "description", "instruction"} - p.keys()
        if missing:
            raise ValueError(f"profile {p.get('id')!r} is missing {sorted(missing)}")
        result[p["id"]] = p
    return result


def get_profile(profile_id: str, path: Path = config.PROFILES_PATH) -> dict:
    profiles = load_profiles(path)
    if profile_id not in profiles:
        raise KeyError(f"unknown profile {profile_id!r}; choose from {list(profiles)}")
    return profiles[profile_id]


def main() -> None:
    """Checkpoint 1 demo: print the question bank in order."""
    for i, q in enumerate(load_questions(), start=1):
        print(f"{i:2}. [{q['id']}, {q['type']}] {q['text']}")


if __name__ == "__main__":
    main()

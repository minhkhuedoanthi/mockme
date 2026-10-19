# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
import json
import random

import pytest

from mockme.data import get_profile, load_profiles, load_questions, select_questions


def test_question_bank_has_ten_questions_in_fixed_order():
    questions = load_questions()
    assert len(questions) == 10
    assert [q["id"] for q in questions] == [f"q{i:02}" for i in range(1, 11)]
    assert {q["type"] for q in questions} <= {"behavioral", "technical"}


def test_three_weakness_profiles_plus_control():
    profiles = load_profiles()
    assert list(profiles) == ["no_assumptions", "rambling", "ignores_edge_cases", "control"]


def test_bad_question_type_rejected(tmp_path):
    path = tmp_path / "q.json"
    path.write_text(json.dumps([{"id": "x", "text": "t", "type": "coding", "difficulty": "easy"}]))
    with pytest.raises(ValueError):
        load_questions(path)


def test_unknown_profile_rejected():
    with pytest.raises(KeyError):
        get_profile("nope")


# AI-assisted: Claude Code, 2026-10-18. Prompt: "one interview should only take 30 minute ish"
def test_bank_has_enough_of_each_difficulty():
    questions = load_questions()
    assert sum(q["difficulty"] == "easy" for q in questions) == 4
    assert sum(q["difficulty"] == "medium" for q in questions) == 6
    assert all(q["source"].startswith("LeetCode ") for q in questions)


# AI-assisted: Claude Code, 2026-10-18. Prompt: "maybe 1 question for each session"
def test_default_selection_is_one_medium_question():
    for seed in range(50):
        picked = select_questions(load_questions(), random.Random(seed))
        assert [q["difficulty"] for q in picked] == ["medium"]


def test_custom_mix_is_easy_first_and_distinct():
    for seed in range(50):
        picked = select_questions(load_questions(), random.Random(seed), mix={"easy": 1, "medium": 2})
        assert [q["difficulty"] for q in picked] == ["easy", "medium", "medium"]
        assert len({q["id"] for q in picked}) == 3


def test_selection_is_reproducible_from_seed():
    a = select_questions(load_questions(), random.Random(7))
    b = select_questions(load_questions(), random.Random(7))
    assert a == b


def test_selection_rejects_mix_larger_than_bank():
    with pytest.raises(ValueError):
        select_questions(load_questions(), random.Random(0), mix={"easy": 5})

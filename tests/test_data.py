# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
import json

import pytest

from mockme.data import get_profile, load_profiles, load_questions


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
    path.write_text(json.dumps([{"id": "x", "text": "t", "type": "coding"}]))
    with pytest.raises(ValueError):
        load_questions(path)


def test_unknown_profile_rejected():
    with pytest.raises(KeyError):
        get_profile("nope")

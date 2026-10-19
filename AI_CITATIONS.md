# AI Citations

Every prompt given to an AI tool that produced or changed code in this repository, verbatim.

## 2026-10-18 17:03
Tool: Claude Code (claude-opus-5-5)
Files: .gitignore, .env.example, requirements.txt, pytest.ini, README.md, data/questions.json, data/profiles.json, mockme/__init__.py, mockme/config.py, mockme/data.py, mockme/llm.py, mockme/simulator.py, mockme/session.py, mockme/judge.py, mockme/prompts/simulator_system.txt, mockme/prompts/judge_designed.txt, mockme/prompts/judge_baseline.txt, tests/conftest.py, tests/test_data.py, tests/test_llm.py, tests/test_session.py, tests/test_judge.py
Prompt: "i want to make brand new code and new gir repo"
What it did: Created a new repo implementing the proposal's question bank, weakness profiles, candidate simulator, session runner, API wrapper with retries, designed and baseline judges, and stub-based tests. The ten questions and profile instructions are AI drafts.

## 2026-10-18 17:05
Tool: Claude Code (claude-opus-5-5)
Files: data/questions.json, data/profiles.json
Prompt: "for questions, can you do 10 leetcode questions?"
What it did: Replaced the question bank with ten well-known LeetCode problems, paraphrased with a source field naming each original, and rewrote the profile instructions so each weakness applies to coding problems.

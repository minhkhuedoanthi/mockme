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

## 2026-10-18 17:20
Tool: Claude Code (claude-opus-5-5)
Files: data/questions.json, mockme/config.py, mockme/data.py, mockme/session.py, tests/test_data.py, tests/test_session.py
Prompt: "one interview should only take 30 minute ish"
What it did: Added a difficulty tag to each problem, swapped Course Schedule and LRU Cache for two easy problems, and made each session draw its questions from the bank with a recorded seed.

## 2026-10-18 17:25
Tool: Claude Code (claude-opus-5-5)
Files: mockme/config.py, mockme/prompts/judge_designed.txt, tests/test_data.py, tests/test_session.py, README.md
Prompt: "maybe 1 question for each session"
What it did: Set each session to one medium problem and reworded the designed judge prompt for a single answer.

## 2026-11-06 15:20
Tool: Claude Code (claude-opus-5-5)
Files: mockme/batch.py, mockme/config.py, tests/test_batch.py, README.md, PROGRESS.md
Prompt:
```
Checkpoint 2 and the ethics discussion are done. Next up is Checkpoint 3 on Thu Nov 12, 10 days away. Your 4 profiles and a baseline judge prompt already exist, so you’re slightly ahead of the original plan. This week is for the batch harness and scoring. Next week is for the dashboard and demo prep.

This week (Nov 3–8)

Day	Goal	Hrs
Tue Nov 3	Batch harness: one command runs N sessions across all 4 profiles, unattended, writes one results file (session id, profile, transcript path, judge feedback, baseline feedback). Test with 4 sessions.	2–3
Wed Nov 4	Scoring: a simple matcher that marks hit / false alarm per session for both judge and baseline. Hand-check every row of the 4-session run.	2–3
Thu Nov 5	Compute hit rate and false alarm rate from the results file, judge vs baseline. Fix the hit criteria (the judge missed no_assumptions at CP2, so decide now what counts as “naming” a weakness and write it down).	2
Sat Nov 7	Estimate cost, then run the full batch (around 5 per profile, 20 total). Hand-verify the scores.	3
Sun Nov 8	Fill in the weekly check-in. Commit and tag. Start the dashboard: read the results file, show both metrics side by side.	2–3

Next week (Nov 9–12): finish the dashboard, run a timed 10-minute dry run that includes launching a 5-session batch live, record the backup video Tue night, present Thu.

Small things to do along the way

Before Tuesday, check that the CP3 bullets in your filed proposal match this list. The project CLAUDE.md still describes the old Django version, and your CP2 commitments already differed from it.
Update CLAUDE.md to the Flask/JSON mock-me-2 stack so Claude Code stops working from the wrong spec. I can do that whenever you want.
Keep adding AI_CITATIONS.md entries as you go. Catching up on them right before a checkpoint is how they get missed.
If you haven’t told Webb about the switch from Django to Flask, put it in this week’s check-in.

If you only have time for one thing this week, make it the batch harness and the results file. The dashboard and the metrics are both built on top of them.
```
What it did: Built the batch runner with resume, which the proposal's Checkpoint 3 bullets require, added its tests, and ran the four-session test against gpt-4o. Scoring, hit criteria, and the dashboard were not started.

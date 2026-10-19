# Progress

## 2026-10-18
Did: Started a new repository from scratch, following the filed proposal (Flask, JSON files, OpenAI). Built the question bank loader (mockme/data.py), three weakness profiles plus control (data/profiles.json), the API wrapper with retries and backoff (mockme/llm.py), candidate simulator (mockme/simulator.py), session runner (mockme/session.py), and designed and baseline judges with a prompt preview (mockme/judge.py). 26 pytest tests using a stubbed API, including a test that the judge never receives the profile.
Evidence: initial commit. Network-failure behavior checked by pointing the client at a dead address: four attempts, 2s/4s/8s backoff, failure recorded, partial transcript saved.
Blocked: No real API run yet, because no .env with a key exists in this folder. Python 3.14 is not installed, so the venv uses 3.12.
Learned: openai 3.x still supports chat.completions; its own retries are disabled so the wrapper controls backoff.
Next: Add the key, run one session per profile, read the transcripts to confirm each planted behavior appears, then run both judges on them.
Update (same day): Question bank switched to ten paraphrased LeetCode problems with a source field (data/questions.json). Profile instructions rewritten for coding problems (data/profiles.json). This departs from the proposal's question bank description, which should be updated.

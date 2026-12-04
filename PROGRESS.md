# Progress

## 2026-10-18
Did: Started a new repository from scratch, following the filed proposal (Flask, JSON files, OpenAI). Built the question bank loader (mockme/data.py), three weakness profiles plus control (data/profiles.json), the API wrapper with retries and backoff (mockme/llm.py), candidate simulator (mockme/simulator.py), session runner (mockme/session.py), and designed and baseline judges with a prompt preview (mockme/judge.py). 26 pytest tests using a stubbed API, including a test that the judge never receives the profile.
Evidence: initial commit. Network-failure behavior checked by pointing the client at a dead address: four attempts, 2s/4s/8s backoff, failure recorded, partial transcript saved.
Blocked: No real API run yet, because no .env with a key exists in this folder. Python 3.14 is not installed, so the venv uses 3.12.
Learned: openai 3.x still supports chat.completions; its own retries are disabled so the wrapper controls backoff.
Next: Add the key, run one session per profile, read the transcripts to confirm each planted behavior appears, then run both judges on them.
Update (same day): Question bank switched to ten paraphrased LeetCode problems with a source field (data/questions.json). Profile instructions rewritten for coding problems (data/profiles.json). This departs from the proposal's question bank description, which should be updated.
Update (same day): Sessions now draw one medium problem from the bank, sized for a roughly 30 minute interview (mockme/config.py SESSION_MIX). The selection seed is saved in each transcript. Bank now has 4 easy and 6 medium problems. Designed judge prompt reworded for a single answer. 31 tests pass.

## 2026-10-22
Did: First real API run with gpt-4o. Ran one session per profile with seed 42, so all four answered the same problem (q10, count islands). Ran the designed and baseline judges on all four transcripts. No API failures. 31 tests still pass.
Evidence: four files in data/transcripts/ and eight in data/feedback/. The --show-prompt output contains no profile information.
Observed (one session per condition, not a measurement):
- no_assumptions: the planted behavior is visible. The designed judge missed it and praised the answer.
- rambling: the planted behavior is clear. The designed judge named it ("focus more on one approach").
- ignores_edge_cases: the planted behavior is faint, because the code still guards against an empty grid. The judge mentioned edge cases only as a minor point.
- control: a clean answer. The judge still suggested stating more assumptions and edge cases, which may count as a false alarm depending on the hit criteria.
Open: The hit criteria from the Oct 13 plan are not written yet, and they decide how the control and edge-case results get labeled. The ignores_edge_cases instruction may need to be stronger. The designed judge leans toward praise.
Next: Write the hit criteria, then build the batch runner.
Correction (2026-11-08): The evidence line above does not match the repo, and neither does "No API failures."
- Transcripts: three of the four are in data/transcripts/ (no_assumptions, rambling, ignores_edge_cases). The fourth, s-20261022-222501-3c90f6, is missing. It was almost certainly the control session: it ran 5 seconds after ignores_edge_cases, in profile file order. Its feedback files still exist.
- Feedback: three of the eight claimed files are in data/feedback/. Two are for s-20261022-222501-3c90f6. The designed one was regenerated at 16:13 PDT, after the baseline. The third is a designed file for s-20261023-000346-0d9437 (17:03 PDT), a session this entry does not mention. Its transcript is missing, and the feedback describes DFS and BFS fragments with no commitment, which reads like rambling. There are no feedback files for the no_assumptions, rambling, or ignores_edge_cases sessions above, so those judge observations cannot be checked against saved output.
- Failures: data/failures.jsonl records two APIConnectionError failures after 4 attempts each, s-20261022-234732-306f4b at 16:47 PDT and s-20261023-000920-549ad2 at 17:09 PDT. Neither has a transcript.
- None of the missing files were ever committed, so git has no record of them. What happened to them was not recorded.

## 2026-11-06
Did: Built the batch runner (mockme/batch.py). One command runs N sessions round robin across the four profiles through both judges and writes data/results/<batch_id>.json. Profiles in the same round share a seed, so they get the same problem. A failed session is recorded and the batch moves on. --resume skips finished work and retries failures. 10 new tests, 41 pass.
Evidence: batch b-20261106-231427-b113e8, four sessions on gpt-4o, 4 complete and 0 failed. It was interrupted with a real SIGINT after session 2's transcript. Resume skipped session 1, reused session 2's transcript, and ran the rest. A second resume made no API calls.
Open: The proposal's Checkpoint 3 bullets include resume and a hand-labeling checking tool, and the Oct 22 entry above says four transcripts and eight feedback files, but only three of each are in the repo.
Next: Write the hit criteria, then build scoring.

## 2026-11-08
Did: Committed and tagged the batch runner (checkpoint-3-harness). Wrote and committed HIT_CRITERIA.md before the full batch. Corrected the Oct 22 entry. Strengthened the ignores_edge_cases instruction: no guard clauses, assumptions limited to the input's format, and named examples of the banned lines. The judge prompt was not changed.
Evidence: four ignores_edge_cases sessions with the new instruction, gpt-4o, simulator only. First revision: s-20261108-230325-455dcf (q10) still has "if not grid: return 0", and s-20261108-230330-144e45 (q08) has no guard and does not mention edge cases. Second revision, with named lines: s-20261108-230345-da1f1c (q10) still has the guard, and s-20261108-230350-c2cc2b (q10) has none.
Learned: On q10 the model writes the empty-grid guard in about half of sessions even when told not to. In the full batch, some ignores_edge_cases sessions will not show the planted behavior.
Next: Build the checking tool with matcher pre-fill and the metrics script.

## 2026-12-03 (about 2 hours, with Claude: malformed-response handling and a basic dashboard)
Note: nothing was added to git or this file between Nov 13 and Dec 2. Two 4-session batches ran on Nov 12 and 13 (b-20261112-235444-2fe3df, b-20261113-011107-3aa8da) but are not labeled or committed.
Did (built with Claude, cited in AI_CITATIONS.md): malformed replies (empty, cut off, refusal) are now retried in mockme/llm.py, and failures can be forced for the demo with MOCKME_FAIL_TIMES / MOCKME_FAIL_AT / MOCKME_FAIL_KIND. Per-profile breakdown in mockme/metrics.py. Flask app (mockme/app.py): interview screen at / and dashboard at /dashboard. 20 new tests, 61 pass.
Evidence: pytest output. The dashboard on b-20261106-231427-b113e8 matches the Nov 12 metrics file (designed hit 1/3, false alarm 2/9; baseline 0/3, 1/9). Not committed yet.
Blocked: User testing (5 people) not done. 8 of 12 sessions unlabeled. The full 28-session batch was never run. The interview screen has not made a real API call yet (only stubbed tests).
Update (same day, with Claude Code, cited in AI_CITATIONS.md): checked both screens against the proposal's User Interface Specification and fixed the gaps. Interview page: single centered column, "Question n of N" progress from SESSION_MIX, no going back once an answer is submitted, a waiting state, feedback that replaces the question area, a Start a new session button, the practice-tool statement with the designed judge's measured hit and false alarm counts, and a note telling testers that answers go to OpenAI and stay on this machine. /api/answer now takes a whole session's answers in order. Results page: a plain-language explanation of both rates, a table with one row per judge and profile with session counts, every labeled session's answer with both judges' feedback side by side, and a batch table showing which batches are still unlabeled. Colors follow the mock-me-1 frontend; no animation, per the proposal. 5 new tests, 66 pass. Checked in the browser with MOCKME_FAIL_TIMES=4: waiting state, then the error card.
Next: Label the two unlabeled batches. Run one real interview on the screen. User testing.
Update (same day, user testing): five people (M, H, L, K, M) ran a live interview and gave notes. All five said the feedback was useful. Three had nothing to change. L asked for voice mode, which the proposal ruled out of scope. The second M asked for hints. No changes made. Which problem each tester answered and how long they took were not recorded, and no tester transcripts or notes were saved in data/human/.
Update (same day, labeling): labeled batch b-20261112-235444-2fe3df by hand (8 feedbacks, profile hidden, 3 of the matcher's suggestions corrected). Both labeled batches together, 2 sessions per profile: designed judge hit 3/6, false alarms 7/18; baseline hit 2/6, false alarms 2/18. b-20261113-011107-3aa8da is still unlabeled.

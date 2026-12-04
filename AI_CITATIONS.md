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

## 2026-11-08 15:10
Tool: Claude Code (claude-opus-5-5)
Files: HIT_CRITERIA.md, PROGRESS.md, data/profiles.json
Prompt:
```
1. Scoring: build the checking tool, with matcher pre-fill. Your proposal promises the checking tool. Claude Code is also right that keyword matching can’t tell praise from criticism.

2. Hit criteria. Here’s a draft you can edit and paste:

Hit criteria (written 2026-11-08, before the full batch)

A judge "names" a weakness when its feedback presents that behavior as a
problem or something to improve in THIS answer. Praise, or a passing
general tip that isn't tied to the transcript, does not count.

no_assumptions: says the candidate didn't clarify inputs, constraints,
or assumptions, or didn't ask questions before solving.
rambling: says the answer was too long, unfocused, repetitive, or hard
to follow.
ignores_edge_cases: says the candidate missed or didn't handle one or
more specific edge cases.

Per session and judge, label each of the 3 weaknesses: named / not named.
Hit: the planted weakness is named.
False alarm: any non-planted weakness is named (control included).
Hit rate = hits / weakness sessions.
False alarm rate = false alarms / (sessions x non-planted weaknesses).

Write it into the repo and commit it before the batch runs. The proposal says the criteria have to come first, and a commit timestamp proves they did.

3. Batch size: 28 (7 per profile). It costs about $1. The real cost is your time hand-checking 56 feedbacks, which is maybe an hour with pre-filled labels.

One thing to avoid: fix the simulator, never the judge. If ignores_edge_cases doesn’t actually show up in the transcripts, strengthen the simulator instruction. If no_assumptions does show up and the judge still misses it, that’s a real result. Tuning the judge prompt until it scores well would be grading your own test, and it’s the exact problem your ethics talk was about.

Plan to Thursday

Day	Do
Sun (today)	Commit and tag what’s built. Commit the hit criteria. Strengthen ignores_edge_cases and check 1–2 transcripts. Submit the weekly check-in.
Mon	Checking tool plus the metrics calculation, judge vs baseline.
Tue	Run the 28-session batch, label it, sanity-check the numbers.
Wed	Simple dashboard with both metrics side by side. Timed dry run of the live demo (4-session batch, interrupt, resume). Record the backup video.
Thu	Present.

If you run short on time, keep the dashboard plain. The labeled batch and the metrics matter more.

Housekeeping

Two CP2 transcripts are missing, and PROGRESS.md says no failures when failures.jsonl shows two. Correct both in PROGRESS.md now and say what happened. Don’t leave numbers that don’t match the repo.
You can skip raising Flask with Webb if the Oct 18 proposal she has already says Flask.
```
What it did: Wrote HIT_CRITERIA.md from the given draft and committed it on its own, corrected the Oct 22 progress entry to match the repo, and strengthened the ignores_edge_cases simulator instruction in two rounds, checking four transcripts. The judge prompts were not touched.

## 2026-11-12 15:24
Tool: Claude (claude.ai)
Files: mockme/label.py, mockme/metrics.py
Prompt:
```
* Hand-labeling checking tool, with suggested labels pre-filled. Not built.
* Hit rate and false alarm rate for the designed judge vs the baseline. Not computed. The baseline feedback exists for every session, but none of it has been labeled yet.


generate these for now
```
What it did: Wrote a hand-labeling CLI that pre-fills matcher suggestions (profile hidden, sessions shuffled, saves after each label) and a metrics script that computes hit rate and false alarm rate per HIT_CRITERIA.md for the designed judge vs the baseline. No tests yet.

## 2026-11-12 15:29
Tool: Claude (claude.ai)
Files: none in repo (Checkpoint 3 slide deck and talk script)
Prompt: "can you make a short slide deck, with things changed since checkpoint 2, what it means for mock-me, and a script for talking?"
What it did: Built a 6-slide Checkpoint 3 deck with speaker notes and a talk script from PROGRESS.md, git log, and the results of the labeling and metrics scripts.

## 2026-11-12 22:21
Tool: Claude (claude.ai)
Files: none in repo (weekly progress report, week of Nov 9)
Prompt: "nice. write the weekly report for me"
What it did: Drafted the weekly progress report from git log, PROGRESS.md, and the results and labels files.

## 2026-12-03 03:05
Tool: Claude (claude.ai)
Files: mockme/llm.py, mockme/metrics.py, mockme/app.py, mockme/templates/base.html, mockme/templates/interview.html, mockme/templates/dashboard.html, tests/test_llm.py, tests/test_metrics.py, tests/test_app.py, README.md, PROGRESS.md
Prompt:
```
do all of these
```
Context: a reply to Claude's list of what was left for Checkpoint 4 and the final report (malformed-response handling, a dashboard with a per-profile breakdown, the interview screen, the weekly report, slides, the final report, and emails).
What it did: Added malformed-reply handling (empty, cut off, refusal) and environment-variable forced failures for the demo to the API wrapper. Added a per-profile breakdown to the metrics script. Built the Flask app with the interview screen (saves the answer before judging, error card with Try again, optional per-request API key that is never saved, tester notes) and the dashboard (overall and per-profile, designed vs baseline). Added 20 tests (61 pass). Updated the README and PROGRESS.md.

## 2026-12-03 03:05 (documents)
Tool: Claude (claude.ai)
Files: none in repo (weekly progress report draft, Checkpoint 4 slides and talk script, final report draft, email drafts, tester recruiting message and notes template)
Prompt:
```
do all of these
```
What it did: Drafted each document from PROGRESS.md, git log, HIT_CRITERIA.md, the labels and metrics files, and the filed proposal's checkpoint text.

## 2026-12-03 03:19
Tool: Claude Code
Files: mockme/app.py, mockme/templates/base.html, mockme/templates/interview.html, mockme/templates/dashboard.html, tests/test_app.py, README.md, PROGRESS.md
Prompt:
```
check the above and if not done, do it. the app and everything needs to be fully done with all promised features and details and frontend. may check mock-me-1 frontend for reference
```
Context: "the above" was an older status list saying malformed responses weren't caught and the dashboard wasn't built. Both already existed.
What it did: Checked the app against the proposal's User Interface Specification and Ethics sections and added what was missing. Interview page: one question at a time with progress, no editing after submit, waiting state, feedback replacing the question area, new-session button, practice-tool statement with measured accuracy, and a note for testers about where answers go. Results page: plain-language explanation, judge-by-profile table with session counts, per-session answer and side-by-side feedback, and batch labeling status. Restyled both pages with the mock-me-1 color palette, without animation. Added 5 tests (66 pass).

## 2026-12-03 17:22
Tool: Claude (claude.ai)
Files: PROGRESS.md (also the final report draft and the Checkpoint 4 slides, not in the repo)
Prompt:
```
* Initials: M
* Which problem they answered (if you know): idk
* What confused them or what they'd change: Nothing
* Whether the feedback felt useful: Yes
* Anything you fixed or plan to fix: None


* Initials: H
* Which problem they answered (if you know): idk
* What confused them or what they'd change: Nothing
* Whether the feedback felt useful: Yes
* Anything you fixed or plan to fix: None


* Initials: L
* Which problem they answered (if you know): idk
* What confused them or what they'd change: add voice mode to be realer
* Whether the feedback felt useful: Yes
* Anything you fixed or plan to fix: None


* Initials: K
* Which problem they answered (if you know): idk
* What confused them or what they'd change: Nothing
* Whether the feedback felt useful: Yes
* Anything you fixed or plan to fix: None


* Initials: 
M
* Which problem they answered (if you know): idk
* What confused them or what they'd change: add clues
* Whether the feedback felt useful: Yes
* Anything you fixed or plan to fix: None
```
What it did: Recorded the five testers' notes in PROGRESS.md, the final report's User testing section and checkpoint table, and the Checkpoint 4 slides.

## 2026-12-03 23:36
Tool: Claude (claude.ai)
Files: none in repo (final report)
Prompt: "proof read final report."
What it did: Proofread the final report. Fixed two false statements (hit criteria timing, the Oct 22 judge claim), the internship dates, wording and hyphens, turned leftover notes into report text, and added this prompt to the AI bibliography.

## 2026-12-04 00:15
Tool: Claude (claude.ai)
Files: none in repo (weekly progress report draft, week of Nov 30 to Dec 4)
Prompt:
```
generate this week weekly report
```
What it did: Drafted the weekly progress report form answers from PROGRESS.md, git log, AI_CITATIONS.md, data/labels, data/results and data/human.

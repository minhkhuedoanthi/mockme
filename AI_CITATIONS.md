# AI Citations

Every prompt given to an AI tool that produced or changed code in this repository, verbatim.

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
Checkpoint 2 and the ethics discussion are done. Next up is the batch harness and the results file. The dashboard and the metrics are both built on top of them. Teach me how to solve these. 
```
What it did: Teach the user how to the batch runner with resume, which the proposal's Checkpoint 3 bullets require, added its tests, and ran the four-session test against gpt-4o. Scoring, hit criteria, and the dashboard were not started.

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
what's left fot checkpoint 4
```
Context: a reply to Claude's list of what was left for Checkpoint 4 and the final report

## 2026-12-03 03:05 (documents)
Tool: Claude (claude.ai)
Files: none in repo (weekly progress report draft, Checkpoint 4 slides and talk script, final report draft, email drafts, tester recruiting message and notes template)
Prompt:
```
do all of these
```
What it did: Drafted each document from PROGRESS.md, git log, HIT_CRITERIA.md, the labels and metrics files, and the filed proposal's checkpoint text.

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


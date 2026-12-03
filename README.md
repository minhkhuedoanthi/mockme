# MockMe

A written mock interview system that evaluates its own feedback. CSC 498 Senior Project, DePauw University, Fall 2026.

A candidate simulator answers a LeetCode-style coding problem while carrying a planted weakness. Each session is one medium problem drawn from a ten-problem bank, sized for a roughly 30 minute interview. A blind judge reads the transcript and writes feedback. Hand-checking whether the judge named the planted weakness gives a hit rate and a false alarm rate, compared against a one-line baseline judge.

## Setup

Requires Python 3.12 or newer.

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env    # then put your OpenAI key in .env
```

`.env` is gitignored. The key is read server-side only and never logged.

## Commands

```
python -m mockme.data                                   # print the question bank in order
python -m mockme.session --profile no_assumptions       # run one simulated session
python -m mockme.session --profile control --seed 42    # reproduce a saved question selection
python -m mockme.judge data/transcripts/<id>.json --show-prompt   # exact judge prompt, no API call
python -m mockme.judge data/transcripts/<id>.json --judge both    # designed + baseline feedback
python -m mockme.batch --sessions 4                     # N sessions across all profiles, both judges
python -m mockme.batch --resume <batch_id>              # finish an interrupted batch, retry failures
python -m mockme.label <batch_id>                       # hand-label a batch (profile hidden, shuffled)
python -m mockme.metrics <batch_id>                     # hit rate and false alarm rate, overall and per profile
python -m mockme.app                                    # interview screen and dashboard at http://127.0.0.1:5050
pytest                                                  # tests, no network, no cost
```

### Forcing failures (Checkpoint 4 demo)

Every model call goes through `mockme/llm.py`, which retries timeouts, connection errors, rate limits, server errors, and malformed replies (empty, cut off, or a refusal) up to 4 attempts with 2s/4s/8s backoff. To show this live:

```
MOCKME_FAIL_TIMES=4 python -m mockme.app      # first submit: 4 forced timeouts, error card; Try again then works
MOCKME_FAIL_TIMES=2 python -m mockme.app      # 2 forced timeouts, then the judge answers on its own
MOCKME_FAIL_KIND=malformed MOCKME_FAIL_TIMES=2 python -m mockme.session --profile control   # forced empty replies
MOCKME_FAIL_AT=2 MOCKME_FAIL_TIMES=4 python -m mockme.batch --sessions 4   # session 1's judge gives up; --resume finishes it
```

`MOCKME_FAIL_AT` is the attempt number (counted across the whole run) where forced failures start. Forced attempts never reach the API, so they cost nothing.

Profiles: `no_assumptions`, `rambling`, `ignores_edge_cases`, `control`.

## Layout

| Path | What it is |
|---|---|
| `data/questions.json` | Ten paraphrased LeetCode problems, tagged easy or medium |
| `data/profiles.json` | Three weakness profiles and the control |
| `data/transcripts/` | One JSON file per session |
| `data/feedback/` | One JSON file per session and judge |
| `data/results/` | One JSON file per batch: a row per session with profile, transcript path, and both judges' feedback |
| `data/failures.jsonl` | API failures recorded by session id (gitignored) |
| `data/labels/` | Hand labels per batch, from `mockme.label` |
| `data/human/` | Interview screen transcripts, feedback, and tester notes (gitignored, never committed) |
| `mockme/app.py`, `mockme/templates/` | The two screens: interview (`/`: one question at a time with progress, no going back, practice-tool statement, feedback replaces the question) and results dashboard (`/dashboard`: plain-language explanation, judge-by-profile table, per-profile breakdown, every labeled session's answer with both judges' feedback side by side, and each batch's labeling status) |
| `mockme/prompts/` | Simulator and judge prompt text |
| `mockme/llm.py` | The single API wrapper: retries, backoff, rate limiting |

## Tool versions

| Tool | Version |
|---|---|
| Python | 3.12.5 (proposal lists 3.14.3, which is not installed on this machine) |
| Flask | 3.1.3 |
| openai | 3.22.1 |
| python-dotenv | 1.2.3 |
| pytest | 9.1.1 |
| Git | 2.46.2 |

Version changes during the semester are logged here.

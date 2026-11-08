# AI-assisted: Claude Code, 2026-10-18. Prompt: "i want to make brand new code and new gir repo"
"""Paths and model settings shared by every stage of the pipeline."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"

QUESTIONS_PATH = DATA_DIR / "questions.json"
PROFILES_PATH = DATA_DIR / "profiles.json"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
FEEDBACK_DIR = DATA_DIR / "feedback"
RESULTS_DIR = DATA_DIR / "results"
FAILURES_PATH = DATA_DIR / "failures.jsonl"

MODEL = os.environ.get("MOCKME_MODEL", "gpt-4o")

# AI-assisted: Claude Code, 2026-10-18. Prompt: "one interview should only take 30 minute ish"
# AI-assisted: Claude Code, 2026-10-18. Prompt: "maybe 1 question for each session"
# One interview should take about 30 minutes: a single medium problem drawn
# from the bank per session. Easy problems stay in the bank for other mixes.
SESSION_MIX = {"medium": 1}

# The simulator runs hot so answers vary across sessions; the judge runs cold
# for consistency. Final values are to be recorded in the final report.
SIMULATOR_TEMPERATURE = 0.9
JUDGE_TEMPERATURE = 0.2


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()

# AI-assisted: Claude (claude.ai), 2026-11-12. Prompt: see AI_CITATIONS.md, entry 2026-11-12 15:24 ("generate these for now")
"""Hand-labeling checking tool with matcher pre-fill.

Usage:
    python -m mockme.label <batch_id>             # label by hand, matcher suggestions pre-filled
    python -m mockme.label <batch_id> --prefill   # write matcher suggestions only (unverified)

For each completed session and each judge, the matcher suggests which of the
three weaknesses the feedback names (rules in HIT_CRITERIA.md). The labeler
reads the feedback and accepts or corrects the suggestion. The session's
profile is never shown while labeling, and sessions are shuffled so the round
robin order does not give the profile away.

Labels are saved after every answer to data/labels/<batch_id>.json, so
labeling can stop and pick up where it left off.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

RESULTS_DIR = Path("data/results")
LABELS_DIR = Path("data/labels")
JUDGES = ["designed", "baseline"]
WEAKNESSES = ["no_assumptions", "rambling", "ignores_edge_cases"]
CODES = {"a": "no_assumptions", "r": "rambling", "e": "ignores_edge_cases"}

# Topic words per weakness. A sentence only counts if it also reads as a
# critique, because praise ("you handled edge cases well") uses the same words.
TOPIC = {
    "no_assumptions": r"assum|clarif|constraint|ask(?:ing|ed)?\b.{0,20}question|input (?:format|size|range)",
    "rambling": r"rambl|concise|verbose|wordy|lengthy|too long|unfocused|\bfocus|repetit|hard to follow|streamlin|tangent",
    "ignores_edge_cases": r"edge case|corner case|\bempty\b|\bnull\b|boundary|edge condition",
}
CRITIQUE = (r"\b(could|should|consider|missing|missed|didn't|did not|not|lack|lacked|lacking|improve|"
            r"more|would benefit|however|but|try|next time|without|forgot|overlook|overlooked)\b")


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if s.strip()]


def suggest(feedback):
    """Return {weakness: evidence sentence} for weaknesses the matcher thinks are named."""
    found = {}
    for sent in sentences(feedback):
        low = sent.lower()
        if not re.search(CRITIQUE, low):
            continue
        for w in WEAKNESSES:
            if w not in found and re.search(TOPIC[w], low):
                found[w] = sent
    return found


def load_batch(batch_id):
    path = RESULTS_DIR / f"{batch_id}.json"
    if not path.exists():
        sys.exit(f"No results file at {path}")
    return json.loads(path.read_text())


def load_labels(batch_id):
    path = LABELS_DIR / f"{batch_id}.json"
    if path.exists():
        return json.loads(path.read_text())
    return {"batch_id": batch_id, "criteria": "HIT_CRITERIA.md", "labels": {}}


def save_labels(data):
    LABELS_DIR.mkdir(parents=True, exist_ok=True)
    path = LABELS_DIR / f"{data['batch_id']}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    tmp.replace(path)


def parse_answer(answer, suggested):
    answer = answer.strip().lower()
    if answer == "":
        return suggested
    if answer == "-":
        return []
    named = []
    for ch in answer.replace(",", " ").split():
        for c in ch:
            if c not in CODES:
                raise ValueError(c)
            if CODES[c] not in named:
                named.append(CODES[c])
    return named


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("batch_id")
    p.add_argument("--prefill", action="store_true", help="write matcher suggestions without asking")
    args = p.parse_args(argv)

    batch = load_batch(args.batch_id)
    data = load_labels(args.batch_id)
    sessions = [s for s in batch["sessions"] if s.get("status") == "complete"]
    order = list(sessions)
    random.Random(args.batch_id).shuffle(order)

    todo = [(s, j) for s in order for j in JUDGES
            if not data["labels"].get(s["session_id"], {}).get(j, {}).get("verified")]
    print(f"{len(sessions)} complete sessions, {len(todo)} feedbacks to label.")
    if not args.prefill and todo:
        print("Codes: a = no_assumptions, r = rambling, e = ignores_edge_cases, - = none named, "
              "Enter = accept suggestion, q = save and quit")

    for i, (s, judge) in enumerate(todo, 1):
        feedback = s.get(f"{judge}_feedback") or ""
        found = suggest(feedback)
        suggested = [w for w in WEAKNESSES if w in found]
        entry = data["labels"].setdefault(s["session_id"], {"profile_id": s["profile_id"]})

        if args.prefill:
            entry[judge] = {"named": suggested, "suggested": suggested, "verified": False}
            continue

        print("\n" + "=" * 78)
        print(f"[{i}/{len(todo)}] session {s['session_id']}  judge: {judge}")
        print("=" * 78)
        print(feedback)
        print("-" * 78)
        if found:
            for w, sent in found.items():
                print(f"  suggested {w}: \"{sent[:140]}\"")
        else:
            print("  suggested: none named")
        while True:
            ans = input(f"Named [Enter = {','.join(suggested) or 'none'}]: ")
            if ans.strip().lower() == "q":
                save_labels(data)
                print("Saved. Run again to continue.")
                return
            try:
                named = parse_answer(ans, suggested)
                break
            except ValueError as e:
                print(f"Unknown code {e}. Use a, r, e, - or Enter.")
        entry[judge] = {"named": named, "suggested": suggested, "verified": True}
        save_labels(data)

    save_labels(data)
    print(f"\nLabels written to {LABELS_DIR / (args.batch_id + '.json')}")


if __name__ == "__main__":
    main()

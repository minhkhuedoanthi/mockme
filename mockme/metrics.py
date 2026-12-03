# AI-assisted: Claude (claude.ai), 2026-11-12. Prompt: see AI_CITATIONS.md, entry 2026-11-12 15:24 ("generate these for now")
"""Hit rate and false alarm rate, designed judge vs baseline, from a labels file.

Usage:
    python -m mockme.metrics <batch_id>

Definitions are in HIT_CRITERIA.md:
    Hit rate = hits / weakness sessions
    False alarm rate = false alarms / (sessions x non-planted weaknesses)

Writes data/results/<batch_id>.metrics.json for the dashboard.
"""
import argparse
import json
import sys
from pathlib import Path

from mockme.label import JUDGES, LABELS_DIR, RESULTS_DIR, WEAKNESSES

SHORT = {"no_assumptions": "a", "rambling": "r", "ignores_edge_cases": "e"}


def compute(labels):
    out = {}
    for judge in JUDGES:
        hits = weak = fa = fa_opps = verified = total = 0
        for sid, entry in labels.items():
            lab = entry.get(judge)
            if lab is None:
                continue
            total += 1
            verified += bool(lab.get("verified"))
            named = set(lab["named"])
            planted = entry["profile_id"] if entry["profile_id"] in WEAKNESSES else None
            if planted:
                weak += 1
                hits += planted in named
            others = [w for w in WEAKNESSES if w != planted]
            fa_opps += len(others)
            fa += sum(w in named for w in others)
        out[judge] = {
            "hits": hits, "weakness_sessions": weak,
            "hit_rate": hits / weak if weak else None,
            "false_alarms": fa, "false_alarm_opportunities": fa_opps,
            "false_alarm_rate": fa / fa_opps if fa_opps else None,
            "labeled": total, "verified": verified,
        }
    return out


# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
PROFILES = WEAKNESSES + ["control"]


def compute_by_profile(labels):
    """Per planted profile and judge: how often each weakness was named, plus
    hits and false alarms. Summed over profiles, these match compute()."""
    out = {}
    for profile in PROFILES:
        entries = [e for e in labels.values() if e["profile_id"] == profile]
        planted = profile if profile in WEAKNESSES else None
        others = [w for w in WEAKNESSES if w != planted]
        out[profile] = {}
        for judge in JUDGES:
            labs = [e[judge] for e in entries if judge in e]
            n = len(labs)
            named = {w: sum(w in lab["named"] for lab in labs) for w in WEAKNESSES}
            hits = named[planted] if planted else None
            fa = sum(named[w] for w in others)
            out[profile][judge] = {
                "sessions": n,
                "verified": sum(bool(lab.get("verified")) for lab in labs),
                "named": named,
                "hits": hits,
                "hit_rate": hits / n if planted and n else None,
                "false_alarms": fa,
                "false_alarm_opportunities": n * len(others),
                "false_alarm_rate": fa / (n * len(others)) if n else None,
            }
    return out


def fmt(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("batch_id")
    args = p.parse_args(argv)

    path = LABELS_DIR / f"{args.batch_id}.json"
    if not path.exists():
        sys.exit(f"No labels at {path}. Run: python -m mockme.label {args.batch_id}")
    labels = json.loads(path.read_text())["labels"]
    m = compute(labels)

    print(f"Batch {args.batch_id}: {len(labels)} sessions labeled")
    for judge in JUDGES:
        r = m[judge]
        if r["verified"] < r["labeled"]:
            print(f"  WARNING: {judge} has {r['labeled'] - r['verified']} labels that are matcher "
                  f"suggestions only, not hand-checked")
    print()
    print(f"{'':16}{'Hit rate':>18}{'False alarm rate':>22}")
    for judge in JUDGES:
        r = m[judge]
        print(f"{judge + ' judge':16}{fmt(r['hits'], r['weakness_sessions']):>18}"
              f"{fmt(r['false_alarms'], r['false_alarm_opportunities']):>22}")

    print("\nPer session (a = no_assumptions, r = rambling, e = ignores_edge_cases)")
    print(f"{'profile':20}{'designed named':>16}{'baseline named':>16}")
    for sid, entry in sorted(labels.items(), key=lambda kv: kv[1]["profile_id"]):
        cells = [",".join(SHORT[w] for w in entry.get(j, {}).get("named", [])) or "-" for j in JUDGES]
        print(f"{entry['profile_id']:20}{cells[0]:>16}{cells[1]:>16}")

    # AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
    by_profile = compute_by_profile(labels)
    print("\nPer profile")
    print(f"{'profile':20}{'designed hit':>14}{'baseline hit':>14}{'designed FA':>14}{'baseline FA':>14}")
    for profile, r in by_profile.items():
        d, b = r["designed"], r["baseline"]
        hit = lambda x: fmt(x["hits"], x["sessions"]) if x["hits"] is not None else "-"
        print(f"{profile:20}{hit(d):>14}{hit(b):>14}"
              f"{fmt(d['false_alarms'], d['false_alarm_opportunities']):>14}"
              f"{fmt(b['false_alarms'], b['false_alarm_opportunities']):>14}")

    out = RESULTS_DIR / f"{args.batch_id}.metrics.json"
    out.write_text(json.dumps(
        {"batch_id": args.batch_id, "metrics": m, "by_profile": by_profile}, indent=2))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()

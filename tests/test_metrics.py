# AI-assisted: Claude (claude.ai), 2026-12-03. Prompt: see AI_CITATIONS.md, entry 2026-12-03 03:05 ("do all of these")
from mockme.metrics import compute, compute_by_profile

LABELS = {
    "s1": {"profile_id": "rambling",
           "designed": {"named": ["rambling", "no_assumptions"], "verified": True},
           "baseline": {"named": [], "verified": True}},
    "s2": {"profile_id": "rambling",
           "designed": {"named": [], "verified": True},
           "baseline": {"named": ["rambling"], "verified": True}},
    "s3": {"profile_id": "control",
           "designed": {"named": ["ignores_edge_cases"], "verified": True},
           "baseline": {"named": [], "verified": False}},
    "s4": {"profile_id": "ignores_edge_cases",
           "designed": {"named": ["ignores_edge_cases"], "verified": True},
           "baseline": {"named": ["ignores_edge_cases", "rambling"], "verified": True}},
}


def test_per_profile_counts():
    r = compute_by_profile(LABELS)
    assert r["rambling"]["designed"]["sessions"] == 2
    assert r["rambling"]["designed"]["hits"] == 1
    assert r["rambling"]["designed"]["named"]["no_assumptions"] == 1
    assert r["rambling"]["designed"]["false_alarm_opportunities"] == 4
    assert r["control"]["designed"]["hits"] is None
    assert r["control"]["designed"]["false_alarms"] == 1
    assert r["control"]["designed"]["false_alarm_opportunities"] == 3
    assert r["no_assumptions"]["designed"]["sessions"] == 0
    assert r["no_assumptions"]["designed"]["hit_rate"] is None


def test_per_profile_sums_match_overall():
    overall, by = compute(LABELS), compute_by_profile(LABELS)
    for judge in ("designed", "baseline"):
        assert sum(p[judge]["hits"] or 0 for p in by.values()) == overall[judge]["hits"]
        assert sum(p[judge]["false_alarms"] for p in by.values()) == overall[judge]["false_alarms"]
        assert (sum(p[judge]["false_alarm_opportunities"] for p in by.values())
                == overall[judge]["false_alarm_opportunities"])

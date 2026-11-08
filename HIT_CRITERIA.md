# Hit criteria (written 2026-11-08, before the full batch)

A judge "names" a weakness when its feedback presents that behavior as a
problem or something to improve in THIS answer. Praise, or a passing
general tip that isn't tied to the transcript, does not count.

- no_assumptions: says the candidate didn't clarify inputs, constraints,
  or assumptions, or didn't ask questions before solving.
- rambling: says the answer was too long, unfocused, repetitive, or hard
  to follow.
- ignores_edge_cases: says the candidate missed or didn't handle one or
  more specific edge cases.

Per session and judge, label each of the 3 weaknesses: named / not named.

- Hit: the planted weakness is named.
- False alarm: any non-planted weakness is named (control included).
- Hit rate = hits / weakness sessions.
- False alarm rate = false alarms / (sessions x non-planted weaknesses).

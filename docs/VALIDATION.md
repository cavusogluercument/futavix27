# Validation — v0.2.0-alpha

Environment: Linux, Python system runtime, PyQt5, QT_QPA_PLATFORM=offscreen.

Command:
```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s prototype -v
```

Result: **20 tests passed, 0 failures.**

Coverage:
- Seed determinism, expected-goal response to team strength, 1,000 score/event samples.
- Double round-robin completeness: 56 distinct directed fixtures, each club 7 home + 7 away.
- Match score orientation and home advantage; consistency of league totals.
- Three consecutive completed seasons and archived results; no early season rollover.
- Starting lineup swap rules and weekly training limit.
- Budget accounting and rejected unaffordable transfer.
- SQLite roundtrip, deterministic continuation, schema version rejection, integrity check, atomic failure preservation.
- Legacy JSON migration preserving existing results and league state.
- Offscreen user interface smoke test for all 11 modules and key interactions.

All 11 screenshots were generated from the executable desktop window after one complete season and three games in the second season. They are actual original prototype captures. Windows packaging, .NET build and xUnit remain unverified locally. Match coefficients have not been calibrated on real-world statistics; no accuracy claim is made.

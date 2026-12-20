# Validation — v0.4.0-alpha

Environment: Linux, Python system runtime, PyQt5, QT_QPA_PLATFORM=offscreen.

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s prototype -v
```

Result: **45 tests passed, 0 failures.**

Coverage:
- Original engine, fixture, season, budget, save and UI behavior.
- Local data-pack checks, provider-shaped synthetic conversion, full imported league roster preservation.
- Transfer fee and wage validation, rejection, wage reserve, two-sided accounting, ownership and minimum-squad protection.
- Contract renewal, season expiry and atomic rejection of rollover without enough retained players.
- Injured starters excluded, attack training filter, countdown, minimum lineup protection.
- Rule-based rival recruitment, finance and eligibility.
- SQLite v3 full state roundtrip and deterministic five-week continuation, v1/v2 migration including static legacy opposition and JSON compatibility.
- Three Qt smoke tests navigate all sixteen screens and exercise transfer, renewal, recovery, fixtures, lineup and tactics.

Sixteen screenshots were produced by actual Qt window captures, not mockups. Most show the built-in fictional league after a complete season and eight matches of the next; Data hub shows a separate, fresh four-club fictional pack. The Medical screen captures a seeded three-week injury.

Windows packaging, .NET/xUnit execution, actual licensed datasets, live API calls and real-world match calibration remain unverified.

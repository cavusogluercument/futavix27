# FUTAVIX 27 Roadmap

## Completed — v0.2.0-alpha
- Independent C# Stage 2 source and Python/Qt playable desktop lab.
- 11 functional screens and actual module screenshots.
- Double-round-robin fixtures, venue-dependent finances and score orientation, multi-season rollover and history.
- SQLite career schema with atomic saving; legacy JSON import.
- Slot-based squad editing, positional penalty, weekly training limit.
- Performance analytics and 20 Python test cases.

## Completed — v0.3.0-alpha
- Validated, source-traceable local data packs and an offline API-Football squad converter.
- New career club selection, variable even-numbered leagues, data hub, SQLite v2 and 31 tests.
- Public example contains fictional data only.

## Completed — v0.4.0-alpha
- Persistent rival rosters, finances, rule-based recruitment and dynamic strength.
- Transfer offers, sales, renewals, contract expiry and simulated injuries.
- Four new screens, 16 actual screenshots, SQLite v3 migration and 45 tests.

## Completed — v0.5.0-alpha
- Demo career starts in 2026/27; custom packs and existing saves retain their own season.
- Match intelligence on Overview and Tactics uses the same expected-goals rates as match simulation.
- Read-only tactical report highlights role mismatches, fitness, pressing risk and projected opponent advantage.
- Source-traced seven-league 2026/27 OpenFootball catalog converter and separately importable clubs-only demo career pack generator. Rosters and finances in these demos are fictional.
- Data hub can discover multiple packs in a folder and choose a league; authorized squad exports can use an explicitly fictional game-model fallback without manually entering ratings.

## Next milestones
1. Verify .NET core build and xUnit tests; unify desktop and C# simulation interfaces.
2. Obtain explicit data/game rights; implement authenticated provider synchronization, a full normalized master database and independent rating model.
3. Calibrate the match model against appropriately licensed aggregate statistics.
4. Expand AI managers with richer tactics and scouting; add suspensions, agents, transfer windows, newgen players, retirement, promotions/relegation and multiple leagues.
5. Connect Godot presentation to the C# engine and add event-driven match playback.
6. Add Turkish localization, packaging, save migrations and Windows verification.

Long-term goals: 3D matches, mobile platforms, multiplayer. Not implemented yet.

# Changelog

## 0.4.0-alpha — Career world
- Persisted rival squads and budgets; rule-based rival lineup selection, payroll, training and free-agent recruitment.
- Added fee/wage/term offers, rejection, sales and two-sided transfer accounting.
- Added contract renewals and expiry, injury timers, fit-lineup repair and a persistent inbox.
- Added Contracts, Medical, Rival clubs and Inbox screens; renewed all 16 actual captures.
- Added SQLite v3 with v1/v2 and JSON compatibility; legacy missing opposition identities are not fabricated for custom imports.
- Validated 45 local Python tests. Real-world data, live API, .NET and Windows execution remain unverified.

## 0.3.0-alpha — Data integration foundation
- Added local data-pack validation, club selection and dynamic even-sized leagues (2–40 clubs).
- Added source IDs and dataset manifest persistence in SQLite v2; reads v1 and legacy JSON.
- Added an offline API-Football squad-export converter requiring separate game-model inputs and permission declaration. No live API requests or real data included.
- Added Data hub, fictional sample pack, and 12 actual screenshots.
- Validated 31 Python tests, including custom leagues, conversion and v1 save migration.

## 0.2.0-alpha — Career and persistence
- Added 56-fixture double round robin and managed home/away handling.
- Added season rollover and archives, slot-based team selection and weekly training limits.
- Added versioned SQLite persistence with atomic writes and legacy JSON import.
- Added fixtures and performance analytics screens; updated all 11 actual captures.
- Validated 20 local Python tests. C# source preserved; .NET execution remains unverified.

## 0.1.1-alpha — Desktop management lab
- Added Python/Qt career prototype with nine connected functional modules.
- Added eight unit checks and one UI integration smoke test.
- Captured all nine application screens for documentation.
- Preserved Stage 2 C# core, CLI and xUnit test sources.
- Added data-licensing notes, roadmap, setup instructions and CI.

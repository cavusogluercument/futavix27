# FUTAVIX 27 — v0.5.0-alpha

**Engineer Your Victory.** | Engineering-driven football management simulation

FUTAVIX 27 (FX27) is an independent football management simulation project inspired by the depth of classic football management games. This alpha contains an experimental offline desktop career lab and the previously developed, separate C#/.NET simulation core. The bundled teams and players are fictional test data. Authorized local data packs can initialize a custom career. Demo careers begin in the 2026/27 season; imported packs retain their specified starting season.

![FUTAVIX 27 — Overview](docs/screenshots/overview.png)

## Features at a glance

| Module | Implemented in the desktop lab |
| --- | --- |
| Overview | Club balance, squad fitness, next fixture and recent results |
| Squad | 16-player initial squad, natural/assigned roles, validated starting-slot swaps |
| Tactics | Three formations, player-labelled tactical board, role mismatch penalty, press and tempo settings |
| Match centre | Seeded Poisson score generation, xG and goal-event timeline |
| League | Demo: eight fictional clubs, 14 matchweeks, 56 matches; custom even-numbered leagues supported |
| Transfers | Fee/wage/term offers, rejection, rival recruitment, sales and accounting |
| Training | Attack, defense and recovery; two sessions per matchweek |
| Finance | Weekly wages, home/away match income, transfer ledger |
| Career | Multi-season career, SQLite saves, legacy JSON import, season archive |
| Fixtures | Complete double round-robin schedule with results and filters |
| Analytics | Win rate, goal difference and xG/xGA chart |
| Data hub | Local data-pack import, source metadata, club selection and configurable 2–40 club leagues |
| League folder selection | Validate and choose a league from a folder of separate career packs |
| Contracts | Renewal offers, remaining seasons, expiry and sales |
| Medical | Injury timers, availability, recovery sessions and fit-lineup repair |
| Rival clubs | Persistent opponent rosters, budget, AI selection and recruitment |
| Inbox | Persistent transfer, contract and injury activity |
| Match intelligence | Read-only pre-match xG projection and tactical notes, updated from lineup, formation, pressing and tempo |

Seven optional 2026/27 demo league packs can be generated from separately downloaded OpenFootball CC0 fixture sources using `prototype/openfootball_catalog.py` and `prototype/catalog_to_demo_packs.py` (instructions in [Data pack documentation](docs/DATA_PACKS.md)). Extract the pack archive into a folder and use **Data hub → Import league pack folder** to choose a league and club. Clubs use sourced names; **every player and financial/game rating is fictional**. Each pack starts a separate one-league career. Source fixtures and results are not imported into gameplay.

Private non-commercial 2026/27 packs with real player identities can be loaded together from their ZIP through **Data hub → Import seven-league data ZIP**. Choose one managed club; all seven leagues run in the same career. The repository includes a converter for locally obtained 11footy snapshots in five leagues; the source records and seven finished identity packs are **not** in this public repository. Missing identity details and all game ratings/finances are estimated. See [source terms and conversion](docs/DATA_PACKS.md).

## 2026/27 shared-world screenshots

The following captures show a seven-league **fictional** test career in the current Qt application. All club and player identities in these four images are generated demo data; they do not depict the private real-identity packs.

![Shared-world league table](docs/screenshots/world/world-league.png)
![Shared-world fixtures](docs/screenshots/world/world-fixtures.png)
![Cross-league transfers](docs/screenshots/world/world-transfers.png)
![Shared-world season archive](docs/screenshots/world/world-career.png)

## Screenshots

All images below are actual Qt application window captures from a deterministic demo career after one complete season and eight matches of the next, except Data hub, which shows a freshly initialized four-club fictional data pack. They are not mockups or screenshots of another game.

### Squad management
![Squad management](docs/screenshots/squad.png)

### Tactical board
![Tactical board](docs/screenshots/tactics.png)

### Match centre
![Match centre](docs/screenshots/match-centre.png)

### League standings
![League standings](docs/screenshots/league.png)

### Transfers and scouting
![Transfers](docs/screenshots/transfers.png)

### Training
![Training](docs/screenshots/training.png)

### Club finances
![Finance](docs/screenshots/finance.png)

### Career persistence
![Career](docs/screenshots/career.png)

### Fixtures
![Fixtures](docs/screenshots/fixtures.png)

### Performance analytics
![Analytics](docs/screenshots/analytics.png)

### Data hub and custom league
![Data hub](docs/screenshots/data-hub.png)

### Contracts
![Contracts](docs/screenshots/contracts.png)

### Medical centre
![Medical](docs/screenshots/medical.png)

### Rival club management
![Rival clubs](docs/screenshots/rival-clubs.png)

### Manager inbox
![Inbox](docs/screenshots/inbox.png)

## Real-world data integration (offline foundation)

Open Data hub and choose **Import local data pack**, or try the bundled fictional four-club sample. The import validates player and club IDs, source date, roster, game ratings, and a usage-permission declaration for authorized packs. A new career is initialized with the chosen club, its players, all opponent rosters and budgets, dynamic fixtures and source metadata. The active career is replaced only after confirmation. SQLite v3 retains club/source IDs, rival squads, contracts, injuries and inbox; it reads v1/v2 and older JSON saves.

The API-Football offline converter accepts locally exported `/players/squads` JSON plus an independently provided game-model settings file. No live requests, API key, official database, or real-world dataset are bundled. Read [Data pack documentation](docs/DATA_PACKS.md) for the converter, schema and restrictions.

## Quick start — desktop prototype

Requires Python 3.10+ and a supported PyQt5 installation. Windows PowerShell:

```powershell
git clone https://github.com/cavusogluercument/futavix27.git
cd futavix27
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r prototype/requirements.txt
.\.venv\Scripts\python.exe prototype/app.py
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r prototype/requirements.txt
python prototype/app.py
```

Start on Overview; prepare your formation and use **Play next match** to advance. Sign players, train the squad and save a career from the navigation menu. After the final matchweek, renew expiring contracts or recruit enough players, then start the next season to preserve previous tables/results in the archive. See [career management rules](docs/WORLD_RULES.md). Save to SQLite; legacy JSON saves can be loaded (their existing schedule is retained through the end of that season).

## Testing and reproducing screenshots

```bash
python -m unittest discover -s prototype -v
python prototype/app.py --capture docs/screenshots
```

Set `QT_QPA_PLATFORM=offscreen` for headless Qt execution. The Python suite covers engine, persistence, data-pack validation, synthetic API export conversion, club economy, transfers, contracts, injuries, tactical projections and UI smoke tests across sixteen screens. Windows execution is not yet verified. Screenshots use the application itself via QWidget.grab.

## C# simulation core (existing Stage 2)

Install the .NET 8 SDK (or compatible SDK with the net8.0 targeting pack):

```powershell
dotnet build src/Futavix.Cli/Futavix.Cli.csproj
dotnet test tests/Futavix.Tests/Futavix.Tests.csproj
dotnet run --project src/Futavix.Cli -- 27
```

The C# engine is preserved as the intended long-term core; the Python/Qt lab is a separate, independently implemented prototype. The C# build and xUnit tests could not be run locally because the SDK is unavailable in the authoring environment. CI includes both test suites.

## Architecture

```text
prototype/                   Runnable Python/Qt sandbox
  app.py                     Desktop navigation, tables, tactical pitch
  engine.py                  Career, fixtures, transfers, contract and rival simulation
  world.py                   Lineup eligibility, injury, strength and offer rules
  test_world.py              Career-world ownership, contract, injury and migration tests
  storage.py                 Versioned SQLite persistence and legacy JSON import
  data_pack.py               Validated local data packs and custom career initialization
  api_football_import.py     Offline converter for authorized squad exports
  test_data_pack.py          Data validation, career import and save migration tests
  test_engine.py             Engine regression checks
  test_career_v02.py         Fixtures, season transitions, persistence, migration
  test_ui.py                 Desktop UI smoke test
src/
  Futavix.Core/              C# player and club domain models
  Futavix.MatchEngine/       Independent C# Poisson model
  Futavix.Cli/               C# command-line example
tests/Futavix.Tests/         xUnit tests
docs/
  screenshots/               Sixteen actual application screenshots
  ROADMAP.md                 Milestones and planned work
  DATA_LICENSES.md           Data and brand policy
  SAVE_FORMAT.md             SQLite schema and migration notes
  VALIDATION.md              Validation results and limits
  DATA_PACKS.md              Data format, permission and conversion instructions
  WORLD_RULES.md             Career-world rules and limitations
examples/                    Fictional example data pack
.github/workflows/ci.yml     Automated checks
```

## Simulation scope and limitations

- Bundled data is fictional; authorized packs can be imported locally, but a licensed real-world dataset and live API connection have not been obtained or tested.
- Simplified independent Poisson model; coefficients and simulated xG are illustrative and not calibrated against real football data.
- Full opponent rosters are retained for new careers; rule-based AI selects fit lineups, pays wages and sometimes recruits market players. Older custom saves lacked opponent rosters and retain their static strength summaries. The model is simplified: no detailed AI tactics, bidding wars, agents, transfer windows, staff, 2D animated matches or 3D graphics.
- The formation board is a tactical diagram, not a live match animation.
- Training is limited to two sessions per matchweek. Seasons repeat with the same clubs; no promotion, relegation, retirements or youth generation. The finite market can receive expired contracts but does not generate new youth players. AI renewals follow a simplified automatic rule.
- Qt lab is English-only at present. Godot/C# integration and Turkish localization are future work. SQLite stores the active career, full available rosters, finances, source IDs and inbox, not a complete master football database.
- This is an alpha prototype, not a production-ready commercial game.

## Roadmap and rights

Read the [SQLite data model and migration notes](docs/SAVE_FORMAT.md) and [validation results](docs/VALIDATION.md).

See [the development roadmap](docs/ROADMAP.md) and [data policy](docs/DATA_LICENSES.md). The project is independent of Football Manager and other football games. FUTAVIX is a working name pending trademark clearance. No third-party club logos, photographs, proprietary game assets or databases are distributed.

Source distribution license has not been selected. Third-party dependencies follow their respective licenses; evaluate PyQt5 licensing before any commercial distribution.

**Developer:** Ercüment Çavuşoğlu

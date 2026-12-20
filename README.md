# FUTAVIX 27

**Engineer Your Victory.** | Engineering-driven football management simulation

FUTAVIX 27 (FX27) is an independent football management simulation project. This alpha contains an experimental offline desktop career lab and the previously developed, separate C#/.NET simulation core. All displayed teams and players are fictional test data.

![FUTAVIX 27 — Overview](docs/screenshots/overview.png)

## Features at a glance

| Module | Implemented in the desktop lab |
| --- | --- |
| Overview | Club balance, squad fitness, next fixture and recent results |
| Squad | 16-player initial squad, attributes and reserve promotion |
| Tactics | Three formations, pitch diagram, pressing and tempo settings |
| Match centre | Seeded Poisson score generation, xG and goal-event timeline |
| League | Eight fictional clubs, 14 matchweeks, dynamic standings |
| Transfers | Scouting pool, signing players, budget deduction |
| Training | Attack, defense and recovery sessions |
| Finance | Weekly wages, match income, transfer ledger |
| Career | Local JSON save and load |

## Screenshots

All images below are actual Qt application window captures from a deterministic demo career after three matches. They are not mockups or screenshots of another game.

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

Start on Overview; prepare your formation and use **Play next match** to advance. Sign players, train the squad and save a career from the navigation menu. The current prototype ends after 14 matchweeks.

## Testing and reproducing screenshots

```bash
python -m unittest discover -s prototype -v
python prototype/app.py --capture docs/screenshots
```

Set `QT_QPA_PLATFORM=offscreen` for headless Qt execution. Tested in Linux offscreen mode: **9 Python tests passed** (8 engine checks, 1 UI smoke test navigating all nine screens and exercising tactics, match and transfer). Windows execution is not yet verified. Screenshots use the application itself via QWidget.grab.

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
  engine.py                  Career state and simplified match model
  test_engine.py             Engine regression checks
  test_ui.py                 Desktop UI smoke test
src/
  Futavix.Core/              C# player and club domain models
  Futavix.MatchEngine/       Independent C# Poisson model
  Futavix.Cli/               C# command-line example
tests/Futavix.Tests/         xUnit tests
docs/
  screenshots/               Nine actual application screenshots
  ROADMAP.md                 Milestones and planned work
  DATA_LICENSES.md           Data and brand policy
.github/workflows/ci.yml     Automated checks
```

## Simulation scope and limitations

- Fictional players and clubs only; no live or licensed player database yet.
- Simplified independent Poisson model; coefficients and simulated xG are illustrative and not calibrated against real football data.
- Opponent score simulation is simplified; a full home/away scheduling system, AI managers, injuries, negotiations, staff, 2D animated matches and 3D graphics are not implemented.
- The formation board is a tactical diagram, not a live match animation.
- Training is intentionally unrestricted in this sandbox. Career length is limited to 14 matchweeks; no promotion, relegation or new season transitions.
- Qt lab is English-only at present. Godot/C# integration, SQLite and Turkish localization are future work.
- This is an alpha prototype, not a production-ready commercial game.

## Roadmap and rights

See [the development roadmap](docs/ROADMAP.md) and [data policy](docs/DATA_LICENSES.md). The project is independent of Football Manager and other football games. FUTAVIX is a working name pending trademark clearance. No third-party club logos, photographs, proprietary game assets or databases are distributed.

Source distribution license has not been selected. Third-party dependencies follow their respective licenses; evaluate PyQt5 licensing before any commercial distribution.

**Developer:** Ercüment Çavuşoğlu

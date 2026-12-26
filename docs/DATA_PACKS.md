# Data pack integration — v0.4.0-alpha

The game can initialize a new career using a normalized JSON data pack. The public repository includes only fictional data. Do not commit proprietary snapshots, keys, logos, portraits or paid datasets. Place local authorized snapshots, model settings and output in the ignored `local-data/` folder. Confirm the provider and rights holders allow the intended game use, local caching, distribution and commercial use where applicable. A permission declaration is not a license audit.

## Source strategy

- [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing): CC0 structured identity data; verify accuracy, coverage and separate personality/brand rights.
- [API-Football squads](https://www.api-football.com/news/post/football-players-squads): provider-specific identities and current roster snapshots. See [terms](https://www.api-football.com/terms). No historical season guarantee from this endpoint.
- [StatsBomb open data](https://github.com/hudl/open-data): research and analysis; review permitted uses before incorporating data in a game.
- [FIFPRO commercial](https://www.fifpro.org/en/who-we-are/commercial): player licensing inquiries. Club, league, and other intellectual property may require separate authorization.

## Seven-league 2026/27 source catalog

`prototype/openfootball_catalog.py` normalizes OpenFootball CC0 fixture snapshots for England, Germany, France, Italy, Spain, Netherlands and Türkiye into a source-traced JSON catalog. The raw files belong in `local-data/openfootball/2026-27/<country>/` using the filenames in `SOURCES`; this directory is ignored by Git. Run `python prototype/openfootball_catalog.py local-data/openfootball/2026-27 local-data/openfootball/2026-27/catalog.json` after downloading the seven source files. The catalog contains actual published club names and fixture pairings, but the upstream results can lag behind the calendar. It does not contain player rosters, simulation ratings, wages or budgets, and cannot be imported as a career pack. The engine advances all imported leagues together when their packs share the same starting season; player identities still require appropriately licensed roster sources.

To try the seven clubs-only leagues now, run `python prototype/catalog_to_demo_packs.py local-data/openfootball/2026-27/catalog.json local-data/openfootball/2026-27/demo-packs`. It produces seven importable `.fxpack.json` files. In Data hub choose **Import league pack folder** and select that folder, then choose a league and club. Together these start one simulated world. Each uses actual club names from the cited CC0 fixture source and **entirely fictional FUTAVIX players, ratings, wages, values and budgets**. The importer generates its own double round-robin fixtures; it does not reproduce the source calendar or historical results. These are playable prototypes, never real-squad 2026/27 databases. Refreshing a source snapshot and regenerating the packs may change the club list; an existing SQLite career retains its imported copy.

## Import the private seven-league ZIP

In **Data hub**, choose **Import seven-league data ZIP**, select the locally saved `Futavix_2026-27_7_Real_Identity_Leagues_Private.zip`, then choose the league and club to manage. The game validates and reads the seven `.fxpack.json` entries without extracting them. It starts one 2026/27 world with seven leagues, 132 clubs and 4,616 dated player identities. Keep the ZIP private; its 11footy and FootballSquads source terms permit non-commercial use with attribution and require separate commercial permissions. All numeric ratings, wages, values and budgets in this pack are model estimates.

## Import from the UI

1. Launch the desktop app and open Data hub.
2. Choose the bundled fictional sample, or import a local JSON pack such as `examples/fictional-data-pack.json`.
3. Select a club and confirm creation of a new career. Save the previous career first if needed.
4. Fixtures, finances, squad, tactics, league and analytics now reflect the selected club. Save the new career to SQLite.

The current engine accepts 2–40 clubs (even counts), 11–60 players per club with at least one goalkeeper and ten outfield players, and up to 1,000 free agents. Source manifest, club IDs, all player source IDs, roster ownership and club budgets are retained in newly imported careers. Every opposition roster is persisted, and rule-based AI updates its lineup, fitness and strength. Old v1/v2 custom careers lacked opponent rosters and retain their static summaries; import a new pack to obtain full rosters. Contract and injury fields start with simulated defaults (four seasons and no injury). Fixtures are generated in-game, not actual real fixture lists.

## Format

See the complete, deliberately fictional example. Required top-level fields:
- `schema_version`: 1, `league`, `season`: beginning year.
- `source`: name, reference, as_of (YYYY-MM-DD), rights (`synthetic` or `authorized`), ratings (`simulation inputs`); authorized packs must explicitly set permission_confirmed to true. The reference should identify a permission record without including confidential details.
- `clubs`: distinct id/name, budget (EUR), players.
- Each player: distinct id, display name, exact simulation position (GK, LB, CB, RB, DM, CM, LW, ST, RW), age (16–65), attack and defense (1–100), optional fitness (0–100), value (EUR), wage (EUR/week).
- `free_agents`: optional list using the same player fields.

The importer rejects invalid/duplicate identities, missing source information, missing goalkeeper/outfield slots and invalid numeric bounds. It uses a greedy role-first lineup selector and does not infer precise football positions from broad provider labels. JSON files are capped at 8 MiB. The UI never automatically downloads images or credentials.

## Offline API-Football converter

After obtaining appropriate permission, export the provider's v3 `/players/squads?team=ID` JSON for every selected team. Choose a coherent league and snapshot date. The endpoint identifies current squads, not necessarily the historical season entered in the model. The converter is deliberately offline: it copies player ID, name, age and club ID/name from the exports, but does not treat provider performance scores, roles, wages, market values or budgets as game ratings or facts. Missing ages/model entries or invalid/multiple player IDs cause rejection, not invented data.

Prepare a separate JSON settings file containing:
- league, season, as_of, permission_reference, permission_confirmed (true only when authorized);
- clubs: map from provider team ID strings to objects with budget;
- players: map from provider player ID strings to objects with position, attack, defense, value, wage and optional fitness.

The numeric game-model values must come from our own model or a separately authorized source. Run:

```bash
python prototype/api_football_import.py --settings local-data/model.json --output local-data/league.fxpack.json local-data/squad-*.json
```

Import the resulting pack via Data hub. This converter was tested with synthetic, provider-shaped JSON only; no live API has been called and no real player data has been licensed or imported. Future provider authentication, quota-aware synchronization, roster history, normalized player statistics and rating calibration remain outstanding.

For permitted squad exports with player ages and broad `position` values (`Goalkeeper`, `Defender`, `Midfielder`, `Attacker`), `--fictional-model` removes the need to enter every game rating by hand. The settings file then needs `league`, `season: 2026`, `as_of`, `permission_reference` and `permission_confirmed: true`; run the same command with `--fictional-model`. The converter keeps source IDs, names, ages and broad positions, then assigns narrower tactical roles and generates deterministic **fictional** attack/defense ratings, transfer values, wages and club budgets. It rejects missing ages/positions and duplicate IDs. This is a playable roster identity import, not real player ratings or financial data. Confirm that your provider agreement permits local game use before using it. Do not commit provider exports or credentials.

### Obtaining current squad exports locally

Sign up at [API-Football](https://www.api-football.com/), read its [terms](https://www.api-football.com/terms) for your intended use, and find your API key in your account dashboard. Do not paste the key into chat or source code. Set `API_FOOTBALL_KEY` on your own computer (PowerShell: `$env:API_FOOTBALL_KEY = 'YOUR_KEY'`; bash: `export API_FOOTBALL_KEY='YOUR_KEY'`). Then:

```bash
python prototype/api_football_export.py find-league "Serie A"
python prototype/api_football_export.py export LEAGUE_ID local-data/italy-squads --season 2026
```

Repeat the league lookup/export for the other six leagues, each into a separate empty folder. The lookup shows provider IDs and whether season 2026 is available; free-plan access may differ. Each export fetches `/teams?league=ID&season=2026` and the **current** `/players/squads?team=ID` for each team, retaining only IDs, names, ages, broad positions and team IDs/names. It never overwrites an existing snapshot folder. The API key is read only from the environment, and the local snapshots stay in ignored `local-data/`. The provider's current squads are not guaranteed to represent the 2026/27 opening day or an earlier transfer-window date.

Create a private `local-data/italy-settings.json` such as:

```json
{"league":"Serie A 2026/27","season":2026,"as_of":"2026-12-26",
 "permission_reference":"your documented permission for local game use",
 "permission_confirmed":true}
```

Set `as_of` to the actual export date and confirm permission only if your agreement allows the intended use. Convert it with:

```bash
python prototype/api_football_import.py --fictional-model --settings local-data/italy-settings.json --snapshots-dir local-data/italy-squads --output local-data/italy-2026-27.fxpack.json
```

The converter rejects incomplete squads, duplicate identities, missing ages and unsupported positions. Import the resulting pack in Data hub; keep source exports and resulting real-identity packs private unless redistribution rights are explicitly established.

## Private 2026/27 identity snapshots from 11footy

`prototype/elevenfooty_import.py` converts a locally downloaded 11footy `players.csv.zip` and one league-specific CSV ZIP into a private career pack for England, France, Germany, Italy or Spain. Example:

```bash
python prototype/elevenfooty_import.py local-data/11footy/players.csv.zip local-data/11footy/england.premier-league.csv.zip england local-data/england-2026-27.fxpack.json
```

The converter checks the 2026/27 team list, verifies the source license, retains source player IDs and names, and validates the resulting pack. The reference release is [11footy 2026-11-10](https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10), licensed **CC BY-NC 4.0** with credit to 11footy. Its `current_team_id` is a dated snapshot, not proof of opening-day membership. Missing birth dates produce estimated ages; missing broad positions and every detailed tactical role, game rating and financial value are model estimates. The source files and generated packs belong in ignored `local-data/`, never the public repository.

The separate, private Türkiye and Netherlands packs use FootballSquads.com 2026/27 pages. Its [terms](https://footballsquads.co.uk/tou.htm) permit non-commercial reuse with specified source credit; commercial use requires express permission. Those real-identity packs are distributed to the requester privately, not bundled with the repository. Importing their folder starts one career with all seven leagues advancing together. Choose a managed club in one league; the League and Fixtures screens show the other leagues. Other leagues retain player rosters and budgets for transfers into the managed club. Their weekly lineups update club strengths, match income, wages and fitness. Their fixtures use these model strengths; one unmanaged club can sign an affordable free agent every fourth matchweek. Unmanaged clubs do not yet train or trade with each other. Promotion/relegation and transfers between two unmanaged clubs are not implemented.

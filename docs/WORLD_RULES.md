# Career world rules — v0.4.0-alpha

These are original game mechanics and deliberately simplified, not claims about actual football economics or medical outcomes.

## Transfers and contracts

The Transfers screen selects the free-agent pool or a rival club. An offer supplies a whole-euro fee, weekly wage and 2–5 seasons (including the current one). Offers below the game-model asking fee or existing wage are rejected. An accepted offer requires the fee plus a four-week wage reserve, transfers ownership and credits the selling club if applicable; the managed club has a 60-player cap. A rival refuses a sale if it would lack an eligible goalkeeper or ten eligible outfield players. The Contracts screen can renew a contract with the existing wage or higher; a wage increase requires a four-week reserve for the increase. The sale action finds the funded rival with the highest budget and roster space at the player's game value; no bidding market is simulated.

At season rollover, contracts lose one season. Managed players in the final season enter the market unless renewed, and rollover is blocked if there would be fewer than one goalkeeper and ten outfield players. Rivals use simplified automatic retention with at least two seasons left. There are no transfer windows, agents, variable asking prices or detailed negotiation rounds. The game treats the free-agent pool's listed value as a joining fee.

## Availability

Match fitness falls by five for starters and recovers by two for fit reserves. Previously injured players count down one week per matchweek and recover five fitness points. A seeded game probability based on fitness and press can produce at most one new 1–3 week injury per club per matchweek, provided a fit replacement exists. The probability is not calibrated to medical or sports science data. Invalid or injured starting slots are repaired at kickoff; attack/defense training excludes injured players. Recovery training restores fitness but does not shorten injury timers. Injury reports enter the Inbox.

## AI club world

Every new imported roster is copied into the career. The default league creates seven fictional opponent squads; old custom careers lack missing opposition data and retain static strengths. Before a matchweek, AI selects eligible players by role, rating and fitness, then updates the model strength. Every played fixture affects rival payroll and venue income. AI reserves aged 25 or under can gain one attack point every fourth week, and at most one solvent rival with fewer than 22 players can buy a free agent every fourth week. All transfers conserve ownership and model fees between two league clubs.

The match engine still draws independent Poisson scores and uses a simplified scalar opponent strength. There is no live xG calibration, staff model, multi-league universe, visual match playback or detailed AI tactics.

## Persistence

SQLite v3 and JSON preserve managed and opposition rosters, player source IDs, budgets, contract/injury state, inbox and season history. Schema v1/v2 and older JSON remain readable. Imported provider data stays local; the public sample and demo remain entirely fictional.

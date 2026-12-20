# Career database specification

SQLite save schema version 2 (`PRAGMA user_version=2`); version 1 is read and upgraded on the next save. This is a local single-player career save, not a master database of licensed football facts.

| Table | Contents |
| --- | --- |
| meta | Career year, matchweek, tactics, cash balance, sessions, legacy flag, club, league, strength summaries, source manifest |
| players | Squad and market player records; list order and source IDs preserved |
| standings | Current table |
| results | Every recorded league match (home/away orientation) |
| history | Managed club match statistics and event list as JSON |
| ledger | Ordered monetary transactions |
| season_archive | Completed seasons, standings, results and managed history |

Writes use a temporary database in the destination directory and atomic replacement after validation. Loads are read-only and reject unknown schema versions. An old JSON save can be opened through Career. In-progress v0.1.1 career fixtures are retained until the season ends; old league-wide scores were not recorded and are shown as “Not recorded”. The next season uses the new full round robin. No old scores are invented.

The internal match dictionary retains historical `home` and `away` keys for the managed club and its opponent, even when the managed club is away; the separate `results` table always uses actual home/away ordering. Venue is explicit in managed history.

The format is local and not intended to accept untrusted third-party databases without further validation/hardening.

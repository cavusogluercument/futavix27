"""Versioned SQLite save format; writes are atomic and legacy JSON is supported."""
import json, os, sqlite3, tempfile
from dataclasses import asdict
from pathlib import Path
from contextlib import closing
from engine import Career

SCHEMA_VERSION=3
SCHEMA="""
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE players (pool TEXT NOT NULL CHECK(pool IN ('squad','market')), idx INTEGER NOT NULL,
 name TEXT NOT NULL, position TEXT NOT NULL, age INTEGER NOT NULL, attack INTEGER NOT NULL,
 defense INTEGER NOT NULL, fitness INTEGER NOT NULL, value INTEGER NOT NULL, wage INTEGER NOT NULL, source_id TEXT NOT NULL, contract_years INTEGER NOT NULL, injury_weeks INTEGER NOT NULL,
 PRIMARY KEY(pool,idx));
CREATE TABLE rival_players (club TEXT NOT NULL, idx INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(club,idx));
CREATE TABLE standings (club TEXT PRIMARY KEY, played INTEGER, wins INTEGER, draws INTEGER, losses INTEGER, gf INTEGER, ga INTEGER, points INTEGER);
CREATE TABLE results (week INTEGER, home TEXT, away TEXT, home_goals INTEGER, away_goals INTEGER, PRIMARY KEY(week,home));
CREATE TABLE history (week INTEGER PRIMARY KEY, payload TEXT NOT NULL);
CREATE TABLE ledger (idx INTEGER PRIMARY KEY, description TEXT, amount INTEGER);
CREATE TABLE season_archive (season INTEGER PRIMARY KEY, payload TEXT NOT NULL);
"""
def save_sqlite(career,path):
    career.validate()
    path=Path(path)
    fd,tmp=tempfile.mkstemp(prefix='.futavix-',suffix='.tmp',dir=path.parent);os.close(fd)
    try:
        with closing(sqlite3.connect(tmp)) as db:
            with db:
                db.executescript(SCHEMA)
                db.execute(f'PRAGMA user_version={SCHEMA_VERSION}')
                for k in ('week','budget','formation','press','tempo','season','legacy_schedule','sessions','club','league_name','club_strengths','data_manifest','rival_budgets','news','other_leagues'):
                    value=getattr(career,k)
                    if k=='other_leagues':value={name:{**state,'rosters':{club:[asdict(p) for p in roster] for club,roster in state.get('rosters',{}).items()}} for name,state in value.items()}
                    db.execute('INSERT INTO meta VALUES (?,?)',(k,json.dumps(value)))
                for pool,items in [('squad',career.players),('market',career.market)]:
                    db.executemany('INSERT INTO players VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',[
                        (pool,i,p.name,p.position,p.age,p.attack,p.defense,p.fitness,p.value,p.wage,p.source_id,p.contract_years,p.injury_weeks) for i,p in enumerate(items)])
                db.executemany('INSERT INTO rival_players VALUES (?,?,?)',[(n,i,json.dumps(asdict(p))) for n,roster in career.rivals.items() for i,p in enumerate(roster)])
                db.executemany('INSERT INTO standings VALUES (?,?,?,?,?,?,?,?)',[(n,*v) for n,v in career.standings.items()])
                db.executemany('INSERT INTO results VALUES (?,?,?,?,?)',[(r['week'],r['home'],r['away'],r['home_goals'],r['away_goals']) for r in career.results])
                db.executemany('INSERT INTO history VALUES (?,?)',[(r['week'],json.dumps(r)) for r in career.history])
                db.executemany('INSERT INTO ledger VALUES (?,?,?)',[(i,n,v) for i,(n,v) in enumerate(career.ledger)])
                db.executemany('INSERT INTO season_archive VALUES (?,?)',[(r['season'],json.dumps(r)) for r in career.archives])
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def load_career(path):
    path=Path(path)
    if path.suffix.lower()=='.json':return Career.load(path)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        version=db.execute('PRAGMA user_version').fetchone()[0]
        if version not in (1,2,SCHEMA_VERSION):raise ValueError('Unsupported save version')
        d={row['key']:json.loads(row['value']) for row in db.execute('SELECT * FROM meta')}
        for pool,key in [('squad','players'),('market','market')]:
            columns='name,position,age,attack,defense,fitness,value,wage'+(',source_id' if version>=2 else '')+(',contract_years,injury_weeks' if version>=3 else '')
            d[key]=[dict(row) for row in db.execute(f'SELECT {columns} FROM players WHERE pool=? ORDER BY idx',(pool,))]
        if version>=3:
            d['rivals']={}
            for row in db.execute('SELECT * FROM rival_players ORDER BY club,idx'):
                d['rivals'].setdefault(row['club'],[]).append(json.loads(row['payload']))
            # Preserve club order for deterministic AI activity.
            d['rivals']={n:d['rivals'][n] for n in d['club_strengths'] if n in d['rivals']}
        d['standings']={row['club']:list(row)[1:] for row in db.execute('SELECT * FROM standings')}
        d['results']=[dict(row) for row in db.execute('SELECT * FROM results ORDER BY week,rowid')]
        d['history']=[json.loads(row[0]) for row in db.execute('SELECT payload FROM history ORDER BY week')]
        d['ledger']=[list(row) for row in db.execute('SELECT description,amount FROM ledger ORDER BY idx')]
        d['archives']=[json.loads(row[0]) for row in db.execute('SELECT payload FROM season_archive ORDER BY season')]
    return Career.from_dict(d)

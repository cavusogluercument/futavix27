"""Local, offline data packs. No API credentials, network calls or third-party assets."""
import json
import zipfile
from datetime import date
from pathlib import Path
from dataclasses import asdict
from engine import Career, Player, FORMATIONS, standings, make_players

ROLES=set(sum(FORMATIONS.values(),[]))
RIGHTS=('synthetic','authorized')
MAX_SIZE=8*1024*1024

def require(condition,message):
    if not condition:raise ValueError(message)

def string(value,label):
    require(isinstance(value,str) and bool(value.strip()) and len(value)<=240,label+' must be a nonempty string (max 240 characters)')
    return value.strip()

def integer(value,lower,upper,label):
    require(type(value) is int and lower<=value<=upper,f'{label} must be in {lower}–{upper}')
    return value

def player(raw,seen):
    require(isinstance(raw,dict),'Player must be an object')
    ident=string(raw.get('id'),'Player id')
    require(ident not in seen,'Duplicate player id: '+ident);seen.add(ident)
    position=string(raw.get('position'),'Position')
    require(position in ROLES,'Unsupported position: '+position)
    return Player(string(raw.get('name'),'Name'),position,integer(raw.get('age'),16,65,'Age'),
                  integer(raw.get('attack'),1,100,'Attack'),integer(raw.get('defense'),1,100,'Defense'),
                  integer(raw.get('fitness',100),0,100,'Fitness'),integer(raw.get('value'),0,10**10,'Value'),
                  integer(raw.get('wage'),0,10**8,'Weekly wage'),ident)

def lineup(players):
    available=list(players);starting=[]
    for role in FORMATIONS['4-3-3']:
        allowed=[p for p in available if (p.position=='GK')==(role=='GK')]
        require(bool(allowed),'Roster needs one goalkeeper and ten outfield players')
        p=max(allowed,key=lambda p:(p.position==role,p.rating))
        available.remove(p);starting.append(p)
    return starting+available

def parse_pack(raw):
    require(isinstance(raw,dict) and raw.get('schema_version')==1,'Unsupported data pack version')
    source=raw.get('source');require(isinstance(source,dict),'Source manifest is required')
    rights=source.get('rights');require(rights in RIGHTS,'Pack must be synthetic or explicitly authorized')
    require(source.get('ratings')=='simulation inputs','Ratings must be marked as simulation inputs')
    if rights=='authorized':
        require(source.get('permission_confirmed') is True,'Authorized packs require explicit permission confirmation')
    manifest={k:string(source.get(k),k) for k in ('name','reference','as_of','rights','ratings')}
    try:date.fromisoformat(manifest['as_of'])
    except ValueError:raise ValueError('Source date must use YYYY-MM-DD') from None
    if rights=='authorized':manifest['permission_confirmed']=True
    league=string(raw.get('league'),'League name')
    season=integer(raw.get('season'),1900,2200,'Season')
    clubs=raw.get('clubs');require(isinstance(clubs,list) and 2<=len(clubs)<=40 and len(clubs)%2==0,'Current engine requires 2–40 clubs and an even club count')
    names=set();ids=set();seen=set();parsed=[]
    for c in clubs:
        require(isinstance(c,dict),'Club must be an object')
        name=string(c.get('name'),'Club name');ident=string(c.get('id'),'Club id')
        require(name not in names and ident not in ids,'Duplicate club name or id');names.add(name);ids.add(ident)
        roster=c.get('players');require(isinstance(roster,list) and 11<=len(roster)<=60,'Club roster must contain 11–60 players')
        players=lineup([player(p,seen) for p in roster])
        parsed.append(dict(id=ident,name=name,players=players,strength=round(sum(p.rating for p in players[:11])/11),budget=integer(c.get('budget'),0,10**11,'Budget')))
    free=raw.get('free_agents',[]);require(isinstance(free,list) and len(free)<=1000,'Invalid free agent pool')
    return dict(league=league,season=season,source=manifest,clubs=parsed,free_agents=[player(p,seen) for p in free])

def load_pack(path):
    with Path(path).open('rb') as f:
        data=f.read(MAX_SIZE+1)
    require(len(data)<=MAX_SIZE,'Data pack exceeds 8 MiB limit')
    return parse_pack(json.loads(data))

def load_pack_directory(directory):
    """Discover validated career packs without importing or altering a career."""
    paths=sorted(Path(directory).glob('*.fxpack.json'))
    require(bool(paths),'No .fxpack.json files found in the selected folder')
    require(len(paths)<=50,'Folder contains more than 50 data packs')
    packs=[];names=set()
    for path in paths:
        pack=load_pack(path)
        require(pack['league'] not in names,'Duplicate league name: '+pack['league'])
        names.add(pack['league'])
        packs.append((path,pack))
    return packs

def load_pack_archive(path):
    """Validate a local ZIP of league packs without extracting files to disk."""
    with zipfile.ZipFile(path) as archive:
        names=sorted(n for n in archive.namelist() if n.endswith('.fxpack.json'))
        require(1<=len(names)<=50,'Archive must contain 1–50 league packs')
        require(len(names)==len(set(names)),'Duplicate archive member')
        packs=[];leagues=set()
        for name in names:
            info=archive.getinfo(name)
            require(info.file_size<=MAX_SIZE,'Data pack exceeds 8 MiB limit')
            with archive.open(info) as member:data=member.read(MAX_SIZE+1)
            require(len(data)<=MAX_SIZE,'Data pack exceeds 8 MiB limit')
            pack=parse_pack(json.loads(data))
            require(pack['league'] not in leagues,'Duplicate league name: '+pack['league'])
            leagues.add(pack['league']);packs.append((name,pack))
    return packs

def start_career(pack,club_id):
    selected=next((c for c in pack['clubs'] if c['id']==club_id),None)
    require(selected is not None,'Unknown club id')
    strengths={c['name']:c['strength'] for c in pack['clubs']}
    manifest={**pack['source'],'clubs':{c['name']:c['id'] for c in pack['clubs']},'managed_club_id':club_id}
    career=Career(club=selected['name'],league_name=pack['league'],club_strengths=strengths,
                  season=pack['season'],budget=selected['budget'],standings=standings(strengths),
                  ledger=[('Opening balance',selected['budget'])],players=[Player(**asdict(p)) for p in selected['players']],
                  market=[Player(**asdict(p)) for p in pack['free_agents']],data_manifest=manifest,
                  rivals={c['name']:[Player(**asdict(p)) for p in c['players']] for c in pack['clubs'] if c['id']!=club_id},
                  rival_budgets={c['name']:c['budget'] for c in pack['clubs'] if c['id']!=club_id})
    career.validate();return career

def start_world_career(packs,league_name,club_id):
    """Run all supplied competitions on one calendar, managing one club."""
    require(bool(packs) and len(packs)<=50,'Select 1–50 league packs')
    names=[pack['league'] for pack in packs]
    require(len(names)==len(set(names)),'Duplicate league name')
    seasons={pack['season'] for pack in packs}
    require(len(seasons)==1,'All leagues must have the same starting season')
    ids=[p.source_id for pack in packs for club in pack['clubs'] for p in club['players']]
    require(len(ids)==len(set(ids)),'Duplicate player identity across leagues')
    selected=next((pack for pack in packs if pack['league']==league_name),None)
    require(selected is not None,'Unknown league')
    career=start_career(selected,club_id)
    career.other_leagues={pack['league']:dict(strengths={c['name']:c['strength'] for c in pack['clubs']},
                              standings=standings({c['name']:c['strength'] for c in pack['clubs']}),results=[],
                              rosters={c['name']:[Player(**asdict(p)) for p in c['players']] for c in pack['clubs']},
                              budgets={c['name']:c['budget'] for c in pack['clubs']})
                          for pack in packs if pack is not selected}
    career.validate();return career

def example_pack():
    """A compact public example with fictional identities and simulated finances."""
    clubs=[]
    for j,name in enumerate(('Copper Coast','Pine Valley','Silverport','Aurora Borough')):
        roster=[]
        for i,p in enumerate(make_players(300+j)):
            row=asdict(p);row.pop('source_id');row.pop('contract_years');row.pop('injury_weeks');row.update(id=f'fx-demo-{j}-{i}',name=f'{name.split()[0]} Player {i+1}')
            roster.append(row)
        clubs.append(dict(id=f'fx-demo-club-{j}',name=name,budget=12000000,players=roster))
    return dict(schema_version=1,league='FUTAVIX Example League',season=2026,source=dict(name='FUTAVIX sample pack',reference='Fictional test fixture',as_of='2026-12-20',rights='synthetic',ratings='simulation inputs'),clubs=clubs,free_agents=[])

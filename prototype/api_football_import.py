"""Convert authorized API-Football /players/squads JSON exports into a local FX pack.

No requests to the service are made. The caller must supply a permitted snapshot,
league metadata, and an independent simulation model for roles/ratings/finances.
"""
import argparse, hashlib, json, random
from pathlib import Path
from data_pack import parse_pack, require, MAX_SIZE

def read_json(path):
    with Path(path).open('rb') as f:data=f.read(MAX_SIZE+1)
    require(len(data)<=MAX_SIZE,'Input exceeds 8 MiB')
    return json.loads(data)

def convert(exports,settings):
    require(settings.get('permission_confirmed') is True,'Confirm your snapshot has the necessary usage rights')
    clubs=[]
    for snapshot in exports:
        require(isinstance(snapshot,dict) and not snapshot.get('errors'),'Provider response has errors')
        require(isinstance(snapshot.get('response'),list),'Missing response list')
        for row in snapshot['response']:
            team=row['team'];tid=str(team['id'])
            club_model=settings['clubs'][tid]
            roster=[]
            for p in row['players']:
                pid=str(p['id']);model=settings['players'][pid]
                roster.append(dict(id='api-football:'+pid,name=p['name'],age=p['age'],
                    position=model['position'],attack=model['attack'],defense=model['defense'],
                    fitness=model.get('fitness',100),value=model['value'],wage=model['wage']))
            clubs.append(dict(id='api-football:'+tid,name=team['name'],budget=club_model['budget'],players=roster))
    raw=dict(schema_version=1,league=settings['league'],season=settings['season'],
        source=dict(name='API-Football',reference=settings['permission_reference'],as_of=settings['as_of'],
        rights='authorized',permission_confirmed=True,ratings='simulation inputs'),clubs=clubs,free_agents=[])
    parse_pack(raw);return raw

def convert_with_fictional_model(exports,settings):
    """Keep provider identities; generate transparent, deterministic GAME estimates.

    Requires permission for the snapshot. Position families are provider labels;
    finer tactical roles and all finances/abilities are fictional guesses.
    """
    require(settings.get('permission_confirmed') is True,'Confirm permitted use of the exported squads')
    require(settings.get('season')==2026,'Expected the requested 2026/27 season')
    models={};clubs={};seen=set()
    roles={'Goalkeeper':('GK',),'Defender':('LB','CB','CB','RB'),
           'Midfielder':('DM','CM','CM','LW','RW'),'Attacker':('ST','RW','LW')}
    for snapshot in exports:
        require(isinstance(snapshot,dict) and not snapshot.get('errors'),'Provider response has errors')
        require(isinstance(snapshot.get('response'),list),'Missing response list')
        for row in snapshot['response']:
            tid=str(row['team']['id'])
            require(tid not in clubs,'Duplicate team export: '+tid)
            clubs[tid]={'budget':12000000}  # Fictional starting cash, not club financial data.
            counts={key:0 for key in roles}
            for p in row['players']:
                pid=str(p['id']);require(pid not in seen,'Duplicate player id: '+pid);seen.add(pid)
                family=p.get('position')
                require(family in roles,f'Unsupported provider position for {pid}: {family}')
                role=roles[family][counts[family]%len(roles[family])];counts[family]+=1
                rng=random.Random(int(hashlib.sha256(pid.encode()).hexdigest()[:16],16))
                models[pid]=dict(position=role,attack=rng.randint(65,82),
                                 defense=rng.randint(65,82),value=rng.randint(5,24)*100000,
                                 wage=rng.randint(4,17)*1000)
    generated={**settings,'clubs':clubs,'players':models}
    raw=convert(exports,generated)
    raw['source']['name']='API-Football identities + FUTAVIX fictional model'
    raw['source']['reference']=settings['permission_reference']
    return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--settings',required=True,help='Local permission reference and game-model JSON')
    parser.add_argument('--output',required=True,help='New local FX pack path (must not exist)')
    parser.add_argument('--fictional-model',action='store_true',help='Generate clearly fictional abilities and finances from authorized roster identities')
    parser.add_argument('--snapshots-dir',type=Path,help='Folder of squad-*.json snapshots (works on Windows without glob expansion)')
    parser.add_argument('snapshots',nargs='*',help='Authorized squads endpoint JSON files')
    args=parser.parse_args()
    try:
        paths=sorted(args.snapshots_dir.glob('squad-*.json')) if args.snapshots_dir else args.snapshots
        require(bool(paths),'Supply squad snapshots or --snapshots-dir')
        snapshots=[read_json(p) for p in paths]
        settings=read_json(args.settings)
        raw=(convert_with_fictional_model(snapshots,settings) if args.fictional_model
             else convert(snapshots,settings))
        with Path(args.output).open('x',encoding='utf-8') as f:json.dump(raw,f,ensure_ascii=False,indent=2)
    except (ValueError,KeyError,TypeError,OSError) as e:parser.exit(2,f'Import rejected: {e}\n')
if __name__=='__main__':main()

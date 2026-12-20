"""Convert authorized API-Football /players/squads JSON exports into a local FX pack.

No requests to the service are made. The caller must supply a permitted snapshot,
league metadata, and an independent simulation model for roles/ratings/finances.
"""
import argparse, json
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

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--settings',required=True,help='Local permission reference and game-model JSON')
    parser.add_argument('--output',required=True,help='New local FX pack path (must not exist)')
    parser.add_argument('snapshots',nargs='+',help='Authorized squads endpoint JSON files')
    args=parser.parse_args()
    try:
        raw=convert([read_json(p) for p in args.snapshots],read_json(args.settings))
        with Path(args.output).open('x',encoding='utf-8') as f:json.dump(raw,f,ensure_ascii=False,indent=2)
    except (ValueError,KeyError,TypeError,OSError) as e:parser.exit(2,f'Import rejected: {e}\n')
if __name__=='__main__':main()

"""Create playable single-league demos from a sourced club catalog.

Club names come from the source catalog. EVERY player, ability, wage, value and
budget is fictional simulation data. Source fixtures are not imported.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

from data_pack import parse_pack

POSITIONS = ('GK','LB','CB','CB','RB','DM','CM','CM','LW','ST','RW','GK','CB','CM','ST','RW')


def demo_pack(league, as_of):
    clubs = []
    for club_name in league['clubs']:
        ident = hashlib.sha256((league['country'] + ':' + club_name).encode()).hexdigest()[:12]
        rng = random.Random(int(ident, 16))
        players = []
        for index, position in enumerate(POSITIONS):
            players.append(dict(id=f'fictional:{ident}:{index}',
                                name=f'FUTAVIX Prospect {index+1:02d} ({club_name})',
                                age=rng.randint(18,32), position=position,
                                attack=rng.randint(60,82), defense=rng.randint(60,82),
                                fitness=100, value=rng.randint(5,24)*100000,
                                wage=rng.randint(4,17)*1000))
        clubs.append(dict(id='openfootball:'+ident,name=club_name,budget=12000000,players=players))
    raw=dict(schema_version=1,league=league['name']+' · FUTAVIX demo',season=2026,
             source=dict(name='OpenFootball CC0 club names + fictional FUTAVIX roster',
                         reference=league['source'],as_of=as_of,rights='authorized',
                         permission_confirmed=True,ratings='simulation inputs'),
             clubs=clubs,free_agents=[])
    parse_pack(raw)
    return raw


def create_packs(catalog, directory):
    if catalog['season'] != '2026/27':
        raise ValueError('Expected a 2026/27 source catalog')
    directory = Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    files=[]
    for league in catalog['leagues']:
        path=directory/(league['country']+'-2026-27-demo.fxpack.json')
        path.write_text(json.dumps(demo_pack(league,catalog['as_of']),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        files.append(path)
    return files


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalog',type=Path)
    parser.add_argument('output_dir',type=Path)
    args=parser.parse_args()
    create_packs(json.loads(args.catalog.read_text(encoding='utf-8')),args.output_dir)

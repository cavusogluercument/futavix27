"""Convert 11footy player/team snapshots to private Futavix career packs.

The supplied 11footy data is CC BY-NC 4.0. Use only for permitted
non-commercial work with attribution. Never publish its records in the repo.
Names, source IDs, clubs and available birth dates come from the snapshot;
missing ages, detailed roles, abilities and all finances are GAME estimates.
"""
import argparse
import csv
import hashlib
import io
import json
import random
import zipfile
from collections import defaultdict
from datetime import date
from pathlib import Path

from data_pack import parse_pack

LEAGUES={
    'england':'england.premier-league',
    'france':'france.ligue-1',
    'germany':'germany.bundesliga',
    'italy':'italy.serie-a',
    'spain':'spain.la-liga',
}
RELEASE='https://github.com/fm-devlab/11footy-dataset/releases/tag/11footy-2026-11-10'
ROLES={'goalkeeper':('GK',),'defender':('LB','CB','CB','RB'),
       'midfielder':('DM','CM','CM','LW','RW'),'forward':('ST','RW','LW'),
       '':('CM','ST','CB','LW','RW')}


def rows(archive,filename):
    with archive.open(filename) as stream:
        return list(csv.DictReader(io.TextIOWrapper(stream,encoding='utf-8-sig')))


def age_of(birth,as_of,seed):
    try:
        born=date.fromisoformat(birth)
        age=as_of.year-born.year-((as_of.month,as_of.day)<(born.month,born.day))
        if 16<=age<=65:return age,False
    except (ValueError,TypeError):pass
    return random.Random(seed).randint(19,29),True


def make_pack(global_players,league_archive,country):
    with zipfile.ZipFile(league_archive) as z:
        version=rows(z,'format_version.csv')[0]
        if version.get('licence')!='CC BY-NC 4.0':raise ValueError('Unexpected dataset licence')
        as_of=date.fromisoformat(version['built_at'][:10])
        seasons=rows(z,'seasons.csv')
        matches=[s for s in seasons if s['season']=='2026']
        if len(matches)!=1:raise ValueError('Missing or ambiguous 2026/27 season')
        sid=matches[0]['season_id']
        competitions={r['competition_id']:r['name'] for r in rows(z,'competitions.csv')}
        competition=competitions[matches[0]['competition_id']]
        ids={r['team_id'] for r in rows(z,'standings.csv') if r['season_id']==sid}
        teams={r['team_id']:r['name'] for r in rows(z,'teams.csv') if r['team_id'] in ids}
    if not 2<=len(ids)<=40 or len(ids)%2 or set(teams)!=ids:
        raise ValueError('Incomplete league clubs')
    grouped=defaultdict(list)
    for p in global_players:
        if p['current_team_id'] in ids:grouped[p['current_team_id']].append(p)
    clubs=[];missing_ages=0;unknown_positions=0
    for tid in sorted(ids,key=lambda tid:teams[tid]):
        if not 11<=len(grouped[tid])<=60:raise ValueError(f'Incomplete squad: {teams[tid]}')
        counts=defaultdict(int);players=[]
        for p in sorted(grouped[tid],key=lambda p:int(p['player_id'])):
            pid=p['player_id'];rng=random.Random(int(hashlib.sha256(pid.encode()).hexdigest()[:16],16))
            family=p['usual_position_group'] if p['usual_position_group'] in ROLES else ''
            if not family:unknown_positions+=1
            role=ROLES[family][counts[family]%len(ROLES[family])];counts[family]+=1
            age,estimated=age_of(p['birth_date'],as_of,int(pid));missing_ages+=estimated
            players.append(dict(id='11footy:'+pid,name=p['name'],age=age,position=role,
                                attack=rng.randint(62,83),defense=rng.randint(62,83),
                                fitness=100,value=rng.randint(5,24)*100000,
                                wage=rng.randint(4,17)*1000))
        if not any(p['position']=='GK' for p in players):raise ValueError(f'Missing goalkeeper: {teams[tid]}')
        clubs.append(dict(id='11footy:team:'+tid,name=teams[tid],budget=12000000,players=players))
    raw=dict(schema_version=1,league=country.title()+' · '+competition+' 2026/27',season=2026,
             source=dict(name='11footy real identities + FUTAVIX estimated game attributes',
                         reference=RELEASE+' (CC BY-NC 4.0; non-commercial use only)',
                         as_of=as_of.isoformat(),rights='authorized',permission_confirmed=True,
                         ratings='simulation inputs'),clubs=clubs,free_agents=[])
    parse_pack(raw)
    return raw,dict(country=country,clubs=len(clubs),players=sum(len(c['players']) for c in clubs),
                    estimated_ages=missing_ages,estimated_positions=unknown_positions,
                    snapshot=as_of.isoformat())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('players_zip',type=Path)
    parser.add_argument('league_zip',type=Path)
    parser.add_argument('country',choices=LEAGUES)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with zipfile.ZipFile(args.players_zip) as z:
        people=rows(z,'players.csv')
    raw,report=make_pack(people,args.league_zip,args.country)
    with args.output.open('x',encoding='utf-8') as out:json.dump(raw,out,ensure_ascii=False,indent=2)
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':main()

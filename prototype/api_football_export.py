"""Export minimal API-Football squad snapshots to ignored local files.

Requires a personal API key in API_FOOTBALL_KEY and permission for the
intended use. /players/squads returns the CURRENT squad, not a historical one.
This module never runs on import and never commits or prints the API key.
"""
import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE='https://v3.football.api-sports.io'


def request(endpoint,params,key):
    url=BASE+'/'+endpoint+'?'+urlencode(params)
    req=Request(url,headers={'x-apisports-key':key,'User-Agent':'FutavixLocalExport/1.0'})
    try:
        with urlopen(req,timeout=30) as response:
            raw=json.load(response)
    except HTTPError as error:
        raise ValueError(f'Provider HTTP {error.code}; check access and quota') from None
    except URLError as error:
        raise ValueError('Cannot reach API-Football') from error
    if raw.get('errors'):
        raise ValueError(f"Provider returned an error for {endpoint}: {raw['errors']}")
    if not isinstance(raw.get('response'),list):
        raise ValueError('Unexpected provider response')
    return raw['response']


def minimal_squad(team,rows):
    if len(rows)!=1 or not isinstance(rows[0].get('players'),list):
        raise ValueError(f"Missing current squad for team {team['id']}")
    players=[]
    for p in rows[0]['players']:
        if (not isinstance(p.get('id'),int) or not p.get('name') or
                not isinstance(p.get('age'),int) or not 16<=p['age']<=65 or
                p.get('position') not in ('Goalkeeper','Defender','Midfielder','Attacker')):
            raise ValueError(f"Team {team['id']} has incomplete player identity, age or position")
        players.append({k:p.get(k) for k in ('id','name','age','position')})
    if len(players)<11:
        raise ValueError(f"Team {team['id']} has fewer than 11 players in the snapshot")
    return dict(errors=[],response=[dict(team=dict(id=team['id'],name=team['name']),players=players)])


def export_league(league_id,season,directory,key):
    """Fetch all teams and current squads, then write without overwriting files."""
    teams=request('teams',{'league':league_id,'season':season},key)
    if not 2<=len(teams)<=40 or len(teams)%2:
        raise ValueError(f'Expected 2–40 even-numbered league teams, got {len(teams)}')
    directory=Path(directory)
    if directory.exists() and any(directory.iterdir()):
        raise ValueError('Output folder must be empty; never overwrite a prior snapshot')
    # Finish all requests and validation before creating any files.
    snapshots=[]
    ids=set()
    for row in teams:
        team=row['team'];tid=team['id']
        if tid in ids:raise ValueError('Duplicate team ID in league response')
        ids.add(tid)
        snapshots.append((tid,minimal_squad(team,request('players/squads',{'team':tid},key))))
    directory.mkdir(parents=True,exist_ok=True)
    for tid,snapshot in snapshots:
        (directory/f'squad-{tid}.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return len(snapshots)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    lookup=sub.add_parser('find-league',help='Look up provider league IDs and available seasons')
    lookup.add_argument('name',help='e.g. Premier League, Serie A, Super Lig')
    export=sub.add_parser('export',help='Save current squad JSON for every team in one league')
    export.add_argument('league_id',type=int)
    export.add_argument('output_dir',type=Path)
    export.add_argument('--season',type=int,default=2026)
    args=parser.parse_args()
    key=os.environ.get('API_FOOTBALL_KEY')
    if not key:parser.exit(2,'Set API_FOOTBALL_KEY in your local environment first.\n')
    try:
        if args.action=='find-league':
            for row in request('leagues',{'search':args.name},key):
                print(row['league']['id'],row['league']['name'],row['country']['name'],
                      '2026 available:',any(s.get('year')==2026 for s in row.get('seasons',[])))
        else:
            print(f"Exported {export_league(args.league_id,args.season,args.output_dir,key)} current squad snapshots to {args.output_dir}")
    except (ValueError,OSError,KeyError,TypeError) as error:
        parser.exit(2,str(error)+'\n')


if __name__=='__main__':main()

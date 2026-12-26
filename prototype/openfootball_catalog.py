"""Build a source-traced 2026/27 league catalog from OpenFootball fixture files.

This catalog describes clubs and fixture snapshots, not player rosters or an
importable Futavix career. OpenFootball updates may lag behind actual results.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

SOURCES = {
    'italy': ('it.1.json', 'football.json/master/2026-27/it.1.json'),
    'germany': ('de.1.json', 'football.json/master/2026-27/de.1.json'),
    'france': ('fr.1.json', 'football.json/master/2026-27/fr.1.json'),
    'spain': ('es.1.json', 'football.json/master/2026-27/es.1.json'),
    'netherlands': ('nl.1.json', 'football.json/master/2026-27/nl.1.json'),
    'england': ('en.1.json', 'football.json/master/2026-27/en.1.json'),
    'turkey': ('2026-27_tr1.txt', 'europe/master/turkey/2026-27_tr1.txt'),
}

TURKISH_MATCH = re.compile(
    r'^\s*(?:\d{1,2}:\d{2}\s+)?(.+?)\s{2,}'
    r'(\d+-\d+(?:\s+\([^)]+\))?|v)\s{2,}(.+?)\s*$', re.M)


def build_catalog(directory, as_of=None):
    directory = Path(directory)
    leagues = []
    for country, (filename, reference) in SOURCES.items():
        path = directory / country / filename
        if country == 'turkey':
            data = path.read_text(encoding='utf-8')
            pairs = TURKISH_MATCH.findall(data)
            if len(pairs) != 306:
                raise ValueError('Turkish source did not yield 306 fixtures')
            fixtures = [dict(home=a.strip(), away=b.strip(), status='played' if result != 'v' else 'scheduled')
                        for a, result, b in pairs]
            title = 'Türkiye Süper Lig 2026/27'
        else:
            raw = json.loads(path.read_text(encoding='utf-8'))
            title = raw['name']
            fixtures = [dict(home=m['team1'], away=m['team2'], date=m.get('date'),
                             status='played' if isinstance(m.get('score'), dict) and m['score'].get('ft')
                             else 'scheduled')
                        for m in raw['matches']]
        clubs = sorted({name for m in fixtures for name in (m['home'], m['away'])})
        if len(clubs) < 2 or len(clubs) % 2 or len(fixtures) != len(clubs) * (len(clubs)-1):
            raise ValueError(f'{country}: incomplete double round-robin source')
        leagues.append(dict(country=country, name=title, clubs=clubs,
                            fixtures=fixtures, source='https://github.com/openfootball/'+reference,
                            fixture_count=len(fixtures), played_in_source=sum(m['status']=='played' for m in fixtures)))
    return dict(season='2026/27',as_of=as_of or date.today().isoformat(),
                license='OpenFootball CC0-1.0',
                caveat='Fixture source snapshots may be stale; no player rosters, ratings, wages or club budgets are included.',
                leagues=leagues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_dir',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(build_catalog(args.input_dir),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

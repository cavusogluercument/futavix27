"""Synthetic ZIP fixtures only; no third-party player data is committed."""
import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from elevenfooty_import import make_pack
from data_pack import parse_pack,start_career


def write_csv(archive,name,fields,records):
    stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=fields)
    writer.writeheader();writer.writerows(records)
    archive.writestr(name,stream.getvalue())


class ElevenFootyImportTests(unittest.TestCase):
    def test_private_snapshot_to_playable_pack(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'league.zip'
            with zipfile.ZipFile(path,'w') as z:
                write_csv(z,'format_version.csv',['licence','built_at'],
                          [dict(licence='CC BY-NC 4.0',built_at='2026-11-10T12:21:18Z')])
                write_csv(z,'seasons.csv',['season','season_id','competition_id'],
                          [dict(season='2026',season_id='1',competition_id='10')])
                write_csv(z,'competitions.csv',['competition_id','name'],
                          [dict(competition_id='10',name='Fixture League')])
                write_csv(z,'standings.csv',['season_id','team_id'],
                          [dict(season_id='1',team_id=str(i)) for i in (1,2)])
                write_csv(z,'teams.csv',['team_id','name'],
                          [dict(team_id=str(i),name=f'Fixture Club {i}') for i in (1,2)])
            players=[]
            for club in (1,2):
                for i in range(11):
                    players.append(dict(player_id=str(club*100+i),name=f'Fixture Player {club}-{i}',
                                        current_team_id=str(club),usual_position_group='goalkeeper' if i==0 else 'midfielder',
                                        birth_date='2000-01-01' if i else ''))
            raw,report=make_pack(players,path,'england')
            self.assertEqual(report['players'],22)
            self.assertEqual(report['estimated_ages'],2)
            career=start_career(parse_pack(raw),raw['clubs'][0]['id'])
            career.simulate()
            self.assertEqual(career.week,2)

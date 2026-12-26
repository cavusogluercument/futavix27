import unittest
import tempfile
from pathlib import Path
from catalog_to_demo_packs import demo_pack,create_packs
from data_pack import parse_pack,start_career,load_pack_directory


class DemoPackTests(unittest.TestCase):
    def test_clubs_are_sourced_but_rosters_are_explicitly_fictional(self):
        league=dict(country='test',name='Test League 2026/27',
                    source='https://github.com/openfootball/example',clubs=['Club A','Club B'])
        first=demo_pack(league,'2026-12-26')
        self.assertEqual(first,demo_pack(league,'2026-12-26'))
        parsed=parse_pack(first)
        self.assertEqual(len(parsed['clubs']),2)
        self.assertTrue(all(p['id'].startswith('fictional:') for c in first['clubs'] for p in c['players']))
        career=start_career(parsed,first['clubs'][0]['id'])
        self.assertEqual(career.season,2026)
        self.assertEqual(career.opponent,'Club B')
        career.simulate()
        self.assertEqual(career.week,2)
    def test_folder_discovery_lists_seven_leagues_without_changing_career(self):
        countries=['italy','turkey','england','germany','france','spain','netherlands']
        catalog=dict(season='2026/27',as_of='2026-12-26',
                     leagues=[dict(country=c,name=c.title()+' 2026/27',
                                   source='https://github.com/openfootball/example',clubs=['Club A','Club B'])
                              for c in countries])
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(len(create_packs(catalog,folder)),7)
            choices=load_pack_directory(folder)
            self.assertEqual(len(choices),7)
            self.assertEqual({p['league'].split()[0].lower() for _,p in choices},set(countries))
            self.assertEqual(len(list(Path(folder).glob('*.fxpack.json'))),7)

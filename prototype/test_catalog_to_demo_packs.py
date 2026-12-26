import unittest
from catalog_to_demo_packs import demo_pack
from data_pack import parse_pack,start_career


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

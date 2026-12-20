import json
import sqlite3
import tempfile
import unittest
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from engine import Career, CLUBS, USER_CLUB, fixtures, match
from storage import save_sqlite,load_career

class CareerV02Tests(unittest.TestCase):
    def test_round_robin(self):
        rounds=fixtures()
        self.assertEqual(len(rounds),14)
        pairs=Counter(p for round_ in rounds for p in round_)
        self.assertEqual(len(pairs),56)
        self.assertTrue(all(v==1 for v in pairs.values()))
        for round_ in rounds:
            self.assertEqual(Counter(n for p in round_ for n in p),Counter(CLUBS))
        for n in CLUBS:
            self.assertEqual(sum(a==n for a,b in pairs),7)
            self.assertEqual(sum(b==n for a,b in pairs),7)
    def test_managed_away_result_mapping(self):
        s=Career()
        for _ in range(14):
            pair=s.next_pair;venue=s.home
            r=s.simulate();record=next(x for x in s.results if x['week']==r['week'] and USER_CLUB in (x['home'],x['away']))
            self.assertEqual((record['home'],record['away']),pair)
            self.assertEqual(record['home_goals'] if venue else record['away_goals'],r['home'])
            self.assertEqual(r['venue'],'Home' if venue else 'Away')
        self.assertEqual(len(s.results),56)
        self.assertEqual(sum(r['venue']=='Home' for r in s.history),7)
        self.assertEqual(sum(r['home'] for r in s.history),s.standings[USER_CLUB][4])
    def test_home_advantage(self):
        h=match(80,80,80,50,50,42,True);a=match(80,80,80,50,50,42,False)
        self.assertGreater(h['xgh'],a['xgh']);self.assertLess(h['xga'],a['xga'])
    def test_three_seasons(self):
        s=Career();age=s.players[0].age
        for i in range(3):
            for _ in range(14):s.simulate()
            self.assertTrue(all(v[0]==14 for v in s.standings.values()))
            self.assertEqual(sum(v[4] for v in s.standings.values()),sum(v[5] for v in s.standings.values()))
            s.next_season()
        self.assertEqual(s.season,2029);self.assertEqual(s.week,1);self.assertEqual(s.players[0].age,age+3)
        self.assertEqual(len(s.archives),3);self.assertTrue(all(len(a['results'])==56 for a in s.archives))
        self.assertEqual(sum(v for _,v in s.ledger),s.budget)
    def test_early_season_transition_blocked(self):
        with self.assertRaises(ValueError):Career().next_season()
    def test_lineup_swap(self):
        s=Career();p=s.players[11]
        s.swap(11,0);self.assertEqual(s.players[0],p)
        with self.assertRaises(ValueError):s.swap(14,0)
        with self.assertRaises(ValueError):s.swap(11,5)
        s.swap(14,9);self.assertEqual(s.players[9].position,'ST')
        s.simulate()
    def test_training_limit(self):
        s=Career();s.train('Attack');s.train('Recovery')
        with self.assertRaises(ValueError):s.train('Defense')
        s.simulate();self.assertEqual(s.sessions,0);s.train('Defense')
    def test_sqlite_roundtrip_and_archive(self):
        s=Career();s.buy(0)
        for _ in range(14):s.simulate()
        s.next_season();s.simulate();s.train('Attack')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'career.sqlite';save_sqlite(s,p)
            l=load_career(p)
            self.assertEqual(json.loads(json.dumps(asdict(s))),json.loads(json.dumps(asdict(l))))
            self.assertEqual(s.simulate(),l.simulate())
            save_sqlite(l,p);self.assertEqual(load_career(p).week,l.week)
            with sqlite3.connect(p) as db:self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
    def test_json_legacy_import(self):
        s=Career();s.legacy_schedule=True;s.simulate();d=asdict(s)
        for k in ('season','results','archives','legacy_schedule','sessions'):d.pop(k)
        for r in d['history']:r.pop('venue')
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'old.json';p.write_text(json.dumps(d))
            l=load_career(p);self.assertTrue(l.legacy_schedule)
            self.assertEqual(l.history[0]['venue'],'Home')
            self.assertEqual(l.standings,s.standings);self.assertEqual(l.budget,s.budget)
            for _ in range(13):l.simulate()
            l.next_season();self.assertFalse(l.legacy_schedule)
            self.assertEqual(len(l.archives),1)
    def test_unknown_db_version(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'future.sqlite'
            with sqlite3.connect(p) as db:db.execute('PRAGMA user_version=99')
            with self.assertRaises(ValueError):load_career(p)
    def test_invalid_save_not_overwritten(self):
        s=Career()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'career.sqlite';save_sqlite(s,p)
            before=p.read_bytes();s.week=999
            with self.assertRaises(ValueError):save_sqlite(s,p)
            self.assertEqual(p.read_bytes(),before)

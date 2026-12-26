import tempfile, unittest
from dataclasses import asdict
from pathlib import Path
from engine import Career, match
class EngineTests(unittest.TestCase):
    def test_preview_matches_simulation_without_changing_career(self):
        s=Career();before=asdict(s);preview=s.match_preview()
        self.assertEqual(asdict(s),before)
        result=s.simulate()
        self.assertEqual(preview['xg_for'],result['xgh'])
        self.assertEqual(preview['xg_against'],result['xga'])
        self.assertEqual(s.season,2026)
    def test_preview_responds_to_tactics(self):
        s=Career();baseline=s.match_preview()
        s.tempo=90;s.press=90
        aggressive=s.match_preview()
        self.assertGreater(aggressive['xg_for'],baseline['xg_for'])
        self.assertLess(aggressive['xg_against'],baseline['xg_against'])
        self.assertTrue(any('injury risk' in note for note in aggressive['notes']))
    def test_seed(self):
        self.assertEqual(match(80,75,74,70,65,42),match(80,75,74,70,65,42))
    def test_strength(self):
        self.assertGreater(match(90,75,74,70,65,42)['xgh'],match(60,75,74,70,65,42)['xgh'])
    def test_results(self):
        for i in range(1000):
            r=match(80,75,74,70,65,i)
            self.assertGreaterEqual(r['home'],0)
            self.assertGreaterEqual(r['away'],0)
            self.assertEqual(len(r['events']),r['home']+r['away'])
    def test_season(self):
        s=Career()
        for _ in range(14):s.simulate()
        self.assertEqual(s.week,15)
        self.assertTrue(all(v[0]==14 and v[0]==sum(v[1:4]) for v in s.standings.values()))
        self.assertEqual(sum(v[4] for v in s.standings.values()),sum(v[5] for v in s.standings.values()))
        self.assertEqual(sum(v for _,v in s.ledger),s.budget)
        with self.assertRaises(ValueError):s.simulate()
    def test_transfer(self):
        s=Career();p=s.market[0];b=s.budget;s.buy(0)
        self.assertEqual(s.budget,b-p.value);self.assertIn(p,s.players);self.assertNotIn(p,s.market)
    def test_insufficient_funds(self):
        s=Career(budget=0)
        with self.assertRaises(ValueError):s.buy(0)
        self.assertEqual(len(s.players),16)
    def test_training(self):
        s=Career();p=s.players[0];a=p.attack;f=p.fitness
        s.train('Attack');self.assertEqual(p.attack,a+1);self.assertEqual(p.fitness,f-3)
        s.train('Recovery');self.assertEqual(p.fitness,min(100,f+3))
    def test_save_roundtrip(self):
        s=Career();s.simulate();s.buy(0);s.train('Defense')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'career.json';s.save(p);loaded=Career.load(p);loaded.save(Path(d)/'copy.json')
            self.assertEqual(p.read_text(),(Path(d)/'copy.json').read_text())
if __name__=='__main__':unittest.main()

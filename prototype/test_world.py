import json, unittest, tempfile, sqlite3
from dataclasses import asdict
from contextlib import closing
from pathlib import Path
from engine import Career
from world import eligible,update_fitness
from data_pack import example_pack,parse_pack,start_career
from storage import save_sqlite,load_career

class WorldTests(unittest.TestCase):
    def test_import_preserves_all_rosters(self):
        pack=parse_pack(example_pack())
        s=start_career(pack,pack['clubs'][0]['id'])
        self.assertEqual(sum(len(r) for r in s.rivals.values()),48)
        self.assertEqual({p.source_id for r in [s.players,*s.rivals.values()] for p in r},
                         {p.source_id for c in pack['clubs'] for p in c['players']})
    def test_rival_purchase_moves_ownership_and_money(self):
        s=Career();n=next(iter(s.rivals));p=s.rivals[n][12];b=s.budget;rb=s.rival_budgets[n];fee=p.value
        self.assertTrue(s.transfer_offer(n,12,fee,p.wage,3))
        self.assertIn(p,s.players);self.assertNotIn(p,s.rivals[n])
        self.assertEqual(s.budget,b-fee);self.assertEqual(s.rival_budgets[n],rb+fee)
        self.assertEqual(p.contract_years,3);self.assertEqual(sum(v for _,v in s.ledger),s.budget)
    def test_reject_low_offer_without_moving_money(self):
        s=Career();n=next(iter(s.rivals));p=s.rivals[n][12];b=s.budget;rb=s.rival_budgets[n]
        self.assertFalse(s.transfer_offer(n,12,p.value-1,p.wage,3))
        self.assertIn(p,s.rivals[n]);self.assertNotIn(p,s.players)
        self.assertEqual((s.budget,s.rival_budgets[n]),(b,rb))
        self.assertIn('rejected',s.news[-1]['message'])
    def test_wage_reserve_and_invalid_terms(self):
        s=Career();p=s.market[0];s.budget=p.value
        with self.assertRaisesRegex(ValueError,'wage reserve'):s.transfer_offer(None,0,p.value,p.wage,3)
        with self.assertRaises(ValueError):s.transfer_offer(None,0,p.value,p.wage,-1)
    def test_sell_balances_and_no_duplicate(self):
        s=Career();p=s.players[-1];b=s.budget;total=b+sum(s.rival_budgets.values())
        name=s.sell(len(s.players)-1);self.assertIn(p,s.rivals[name]);self.assertNotIn(p,s.players)
        self.assertEqual(s.budget,b+p.value);self.assertEqual(total,s.budget+sum(s.rival_budgets.values()))
        self.assertTrue(eligible(s.players));self.assertEqual(sum(v for _,v in s.ledger),s.budget)
    def test_protect_minimum_squad(self):
        s=Career();s.players=s.players[:11];p=s.players[0]
        with self.assertRaises(ValueError):s.sell(0)
        n=next(iter(s.rivals));s.rivals[n]=s.rivals[n][:11];p=s.rivals[n][0]
        self.assertFalse(s.transfer_offer(n,0,p.value,p.wage,3))
    def test_contract_renewal_and_expiry(self):
        s=Career();p=s.players[-1];q=s.players[0]
        self.assertFalse(s.renew(0,q.wage-1,4))
        self.assertTrue(s.renew(0,q.wage+500,5))
        p.contract_years=1
        for _ in range(14):s.simulate()
        s.next_season();self.assertNotIn(p,s.players);self.assertIn(p,s.market)
        self.assertEqual(q.contract_years,4)
    def test_contract_rollover_requires_eligible_roster(self):
        s=Career()
        for p in s.players:p.contract_years=1
        for _ in range(14):s.simulate()
        before=asdict(s)
        with self.assertRaisesRegex(ValueError,'Renew or recruit'):s.next_season()
        self.assertEqual(asdict(s),before)
        for i in range(11):self.assertTrue(s.renew(i,s.players[i].wage,3))
        s.next_season();self.assertEqual(len(s.players),11);self.assertTrue(eligible(s.players))
    def test_injury_exclusion_and_timer(self):
        s=Career();p=s.players[0];p.injury_weeks=2
        with self.assertRaises(ValueError):s.swap(0,0)
        before=p.attack;s.train('Attack');self.assertEqual(p.attack,before)
        s.prepare_lineup();self.assertIsNot(s.players[0],p)
        s.simulate();self.assertEqual(p.injury_weeks,1)
        s.simulate();self.assertEqual(p.injury_weeks,0)
    def test_injury_generation_does_not_break_minimal_lineup(self):
        s=Career();roster=s.players[:11]
        for i in range(100):self.assertIsNone(update_fitness(roster,100,i))
        self.assertTrue(eligible(roster))
    def test_rival_ai_owns_and_pays_players(self):
        s=Career();start=sum(len(r) for r in s.rivals.values());market=len(s.market)
        for _ in range(8):s.simulate()
        self.assertGreater(sum(len(r) for r in s.rivals.values()),start)
        self.assertLess(len(s.market),market)
        self.assertTrue(any(n['category']=='Transfer' for n in s.news))
        self.assertTrue(all(eligible(r) for r in s.rivals.values()))
        s.validate()
    def test_v3_persistence_deterministic_world(self):
        s=Career();s.simulate();s.renew(0,s.players[0].wage,5);s.players[12].injury_weeks=2
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'world.sqlite';save_sqlite(s,p);b=load_career(p)
            self.assertEqual(json.loads(json.dumps(asdict(s))),json.loads(json.dumps(asdict(b))))
            for _ in range(5):self.assertEqual(s.simulate(),b.simulate())
            self.assertEqual(json.loads(json.dumps(asdict(s))),json.loads(json.dumps(asdict(b))))
    def test_v2_authorized_save_keeps_static_opponents(self):
        s=start_career(parse_pack(example_pack()),'fx-demo-club-1')
        s.data_manifest['rights']='authorized'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'legacy.sqlite';save_sqlite(s,p)
            with closing(sqlite3.connect(p)) as db:
                with db:
                    db.execute('ALTER TABLE players DROP COLUMN contract_years')
                    db.execute('ALTER TABLE players DROP COLUMN injury_weeks')
                    db.execute('DROP TABLE rival_players')
                    db.execute("DELETE FROM meta WHERE key IN ('rival_budgets','news')")
                    db.execute('PRAGMA user_version=2')
            b=load_career(p)
            self.assertFalse(b.rivals);self.assertEqual(b.club,s.club);self.assertEqual(b.data_manifest,s.data_manifest)
            b.simulate();self.assertEqual(len(b.history),1)

import json, sqlite3, tempfile, unittest, zipfile
from pathlib import Path
from dataclasses import asdict
from contextlib import closing
from collections import Counter
from data_pack import example_pack,parse_pack,start_career,start_world_career,load_pack,load_pack_archive
from api_football_import import convert,convert_with_fictional_model
from engine import Career,Player
from storage import save_sqlite,load_career

class DataPackTests(unittest.TestCase):
    def setUp(self):self.raw=example_pack()
    def test_zip_archive_import(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'leagues.zip'
            with zipfile.ZipFile(path,'w') as archive:
                archive.writestr('fictional.fxpack.json',json.dumps(self.raw))
            packs=load_pack_archive(path)
            self.assertEqual(len(packs),1)
            self.assertEqual(start_world_career([packs[0][1]],self.raw['league'],self.raw['clubs'][0]['id']).season,2026)
            with zipfile.ZipFile(path,'w') as archive:
                archive.writestr('invalid.fxpack.json','{}')
            with self.assertRaises(ValueError):load_pack_archive(path)
    def test_background_free_agent_signing(self):
        first=parse_pack(self.raw)
        raw=example_pack();raw['league']='Second League'
        for club in raw['clubs']:
            club['name']+=' 2';club['id']='second:'+club['id']
            for player in club['players']:player['id']='second:'+player['id']
        career=start_world_career([first,parse_pack(raw)],first['league'],first['clubs'][0]['id'])
        career.market=[Player('Demo Free Agent','ST',24,98,98,100,5000000,1000,'free:1')]
        for club in career.rival_budgets:career.rival_budgets[club]=0
        for _ in range(4):career.simulate()
        state=career.other_leagues['Second League']
        self.assertFalse(career.market)
        self.assertEqual(sum(p.source_id=='free:1' for roster in state['rosters'].values() for p in roster),1)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'signed.sqlite';save_sqlite(career,path)
            loaded=load_career(path)
            self.assertEqual(json.loads(json.dumps(asdict(career))),json.loads(json.dumps(asdict(loaded))))
    def test_shared_world_save_and_season(self):
        first=parse_pack(self.raw)
        second_raw=example_pack();second_raw['league']='Second League'
        for club in second_raw['clubs']:
            club['id']='second-'+club['id']
            for player in club['players']:player['id']='second-'+player['id']
        second=parse_pack(second_raw)
        career=start_world_career([first,second],first['league'],first['clubs'][0]['id'])
        other=career.other_leagues['Second League']
        seller=next(iter(other['rosters']))
        target=other['rosters'][seller][-1]
        previous=other['budgets'][seller]
        career.budget=target.value+4*target.wage+1000000
        self.assertTrue(career.transfer_offer('Second League::'+seller,len(other['rosters'][seller])-1,target.value,target.wage,3))
        self.assertIn(target,career.players)
        self.assertEqual(other['budgets'][seller],previous+target.value)
        initial_fitness=other['rosters'][seller][0].fitness
        career.simulate()
        self.assertEqual(len(career.other_leagues['Second League']['results']),2)
        self.assertEqual(other['rosters'][seller][0].fitness,max(50,initial_fitness-5))
        self.assertNotEqual(other['budgets'][seller],previous+target.value)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'world.sqlite';save_sqlite(career,path)
            loaded=load_career(path)
            self.assertEqual(json.loads(json.dumps(asdict(career))),json.loads(json.dumps(asdict(loaded))))
            self.assertEqual(career.simulate(),loaded.simulate())
        for _ in range(4):career.simulate()
        career.next_season()
        self.assertFalse(career.other_leagues['Second League']['results'])
        self.assertEqual(len(career.archives[0]['other_leagues']['Second League']['results']),12)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'archive.sqlite';save_sqlite(career,path)
            self.assertEqual(len(load_career(path).archives[0]['other_leagues']['Second League']['results']),12)
    def test_pack_selection_and_season(self):
        pack=parse_pack(self.raw)
        for c in pack['clubs']:
            s=start_career(pack,c['id'])
            self.assertEqual(s.club,c['name'])
            self.assertEqual(len(s.schedule),6)
            self.assertEqual(len(Counter(p for week in s.schedule for p in week)),12)
            self.assertTrue(all(p.source_id for p in s.players))
            for _ in range(6):
                r=s.simulate();self.assertTrue(all(n in s.club_strengths for _,n,_ in r['events']))
            self.assertTrue(s.finished);self.assertEqual(len(s.results),12)
            s.next_season()
            self.assertEqual(set(s.standings),set(s.club_strengths));self.assertEqual(len(s.archives),1)
    def test_pack_save_roundtrip(self):
        s=start_career(parse_pack(self.raw),self.raw['clubs'][2]['id']);s.simulate()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'s.sqlite';save_sqlite(s,p);b=load_career(p)
            self.assertEqual(json.loads(json.dumps(asdict(s))),json.loads(json.dumps(asdict(b))))
            self.assertEqual(b.simulate(),s.simulate())
    def test_legacy_sqlite_v1(self):
        s=Career()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'v1.sqlite';save_sqlite(s,p)
            with closing(sqlite3.connect(p)) as db:
                with db:
                    db.execute('ALTER TABLE players DROP COLUMN source_id')
                    db.execute('ALTER TABLE players DROP COLUMN contract_years')
                    db.execute('ALTER TABLE players DROP COLUMN injury_weeks')
                    db.execute('DROP TABLE rival_players')
                    db.execute("DELETE FROM meta WHERE key IN ('club','league_name','club_strengths','data_manifest','rival_budgets','news')")
                    db.execute('PRAGMA user_version=1')
            b=load_career(p);self.assertEqual(json.loads(json.dumps(asdict(s))),json.loads(json.dumps(asdict(b))))
            save_sqlite(b,p)
            with closing(sqlite3.connect(p)) as db:self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],3)
    def test_pack_file(self):
        p=Path(__file__).resolve().parent.parent/'examples'/'fictional-data-pack.json'
        self.assertEqual(load_pack(p)['league'],self.raw['league'])
    def test_duplicate_player(self):
        self.raw['clubs'][1]['players'][0]['id']=self.raw['clubs'][0]['players'][0]['id']
        with self.assertRaisesRegex(ValueError,'Duplicate player'):parse_pack(self.raw)
    def test_missing_goalkeeper(self):
        for p in self.raw['clubs'][0]['players']:p['position']='ST'
        with self.assertRaisesRegex(ValueError,'goalkeeper'):parse_pack(self.raw)
    def test_bad_license_and_unconfirmed(self):
        for rights in ('unknown','authorized'):
            self.raw['source']['rights']=rights
            with self.assertRaises(ValueError):parse_pack(self.raw)
        self.raw['source']['permission_confirmed']=True
        self.assertEqual(parse_pack(self.raw)['source']['rights'],'authorized')
    def test_odd_clubs_rejected(self):
        self.raw['clubs'].pop()
        with self.assertRaisesRegex(ValueError,'even club count'):parse_pack(self.raw)
    def test_invalid_rating(self):
        self.raw['clubs'][0]['players'][0]['attack']=120
        with self.assertRaisesRegex(ValueError,'Attack'):parse_pack(self.raw)
    def test_provider_converter(self):
        # Synthetic provider-shaped fixture, not a live or licensed response.
        settings=dict(league='Test competition',season=2026,as_of='2026-12-20',permission_reference='Synthetic test only',permission_confirmed=True,clubs={},players={})
        exports=[]
        for c in self.raw['clubs']:
            tid=c['id'];settings['clubs'][tid]={'budget':c['budget']}
            players=[]
            for p in c['players']:
                pid=p['id'];settings['players'][pid]={k:p[k] for k in ('position','attack','defense','value','wage')}
                players.append(dict(id=pid,name=p['name'],age=p['age'],photo='not imported'))
            exports.append(dict(errors=[],response=[dict(team=dict(id=tid,name=c['name']),players=players)]))
        raw=convert(exports,settings);pack=parse_pack(raw)
        self.assertEqual(len(pack['clubs']),4);self.assertTrue(pack['clubs'][0]['players'][0].source_id.startswith('api-football:'))
        self.assertNotIn('photo',json.dumps(raw))
        settings['permission_confirmed']=False
        with self.assertRaises(ValueError):convert(exports,settings)
    def test_provider_demo_converter_never_claims_real_ratings(self):
        settings=dict(league='Synthetic 2026/27',season=2026,as_of='2026-12-26',
                      permission_reference='Synthetic fixture',permission_confirmed=True)
        exports=[]
        for ci in range(2):
            positions=['Goalkeeper']+['Defender']*4+['Midfielder']*4+['Attacker']*2
            players=[dict(id=ci*100+i+1,name=f'Fixture Player {ci}-{i}',age=25,
                          position=position,photo='do not copy') for i,position in enumerate(positions)]
            exports.append(dict(errors=[],response=[dict(team=dict(id=ci+1,name=f'Club {ci}'),players=players)]))
        raw=convert_with_fictional_model(exports,settings)
        self.assertEqual(raw,convert_with_fictional_model(exports,settings))
        self.assertIn('fictional model',raw['source']['name'])
        self.assertNotIn('photo',json.dumps(raw))
        self.assertEqual(len(parse_pack(raw)['clubs']),2)
        settings['permission_confirmed']=False
        with self.assertRaises(ValueError):convert_with_fictional_model(exports,settings)

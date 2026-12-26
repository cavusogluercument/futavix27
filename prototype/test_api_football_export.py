import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from api_football_export import export_league


class ExportTests(unittest.TestCase):
    def test_minimal_snapshots_exclude_photos_and_do_not_overwrite(self):
        def fake(endpoint,params,key):
            if endpoint=='teams':return [{'team':{'id':1,'name':'A'}},{'team':{'id':2,'name':'B'}}]
            return [dict(players=[dict(id=params['team']*100+i,name=f'Player {i}',age=23,
                                       position='Goalkeeper' if i==0 else 'Defender',photo='image-url')
                                  for i in range(11)])]
        with tempfile.TemporaryDirectory() as d,patch('api_football_export.request',side_effect=fake):
            out=Path(d)/'snapshots'
            self.assertEqual(export_league(42,2026,out,'test-key'),2)
            self.assertNotIn('image-url',(out/'squad-1.json').read_text())
            self.assertEqual(len(json.loads((out/'squad-1.json').read_text())['response'][0]['players']),11)
            with self.assertRaisesRegex(ValueError,'empty'):
                export_league(42,2026,out,'test-key')

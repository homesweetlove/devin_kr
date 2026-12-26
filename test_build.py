import tempfile
import unittest
from pathlib import Path
import json
from build import build

class BuildTest(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'out'
            build({'example.extension':{'package':{'title':'제목'}}},out)
            self.assertEqual(json.loads((out/'example.extension.i18n.json').read_text(encoding='utf-8'))['contents']['package']['title'],'제목')
    def test_invalid_id(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                build({'../escape':{'package':{'title':'제목'}}},Path(d)/'out')

if __name__=='__main__': unittest.main()

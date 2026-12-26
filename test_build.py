import tempfile
import unittest
from pathlib import Path
import json
from build import build, unique_object, validate_package_keys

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

    def test_case_collision_and_reserved_windows_name(self):
        translations = {'package': {'title': '제목'}}
        for mapping in ({'example.demo': translations, 'Example.Demo': translations},
                        {'CON.demo': translations}):
            with self.subTest(mapping=mapping), tempfile.TemporaryDirectory() as d:
                out = Path(d) / 'out'
                with self.assertRaises(ValueError):
                    build(mapping, out)
                self.assertFalse(out.exists())

    def test_invalid_module_and_key(self):
        for contents in ({'': {'title': '제목'}}, {'package': {'': '제목'}}):
            with self.subTest(contents=contents), tempfile.TemporaryDirectory() as d:
                out = Path(d) / 'out'
                with self.assertRaises(ValueError):
                    build({'example.demo': contents}, out)
                self.assertFalse(out.exists())

    def test_existing_output_is_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'out'
            out.mkdir()
            sentinel = out / 'keep.txt'
            sentinel.write_text('keep')
            with self.assertRaises(FileExistsError):
                build({'example.demo': {'package': {'title': '제목'}}}, out)
            self.assertEqual(sentinel.read_text(), 'keep')

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            json.loads('{"a": 1, "a": 2}', object_pairs_hook=unique_object)

    def test_scan_report_validation(self):
        report = [{'extensions': {'example.demo': {'package.nls.json': {'title': 'Open {0}'}}}}]
        validate_package_keys({'example.demo': {'package': {'title': '{0} 열기'}}}, report)
        for mapping in (
            {'example.demo': {'package': {'title': '열기'}}},
            {'example.demo': {'package': {'unknown': '제목'}}},
            {'unknown.demo': {'package': {'title': '제목'}}},
            {'example.demo': {'runtime': {'title': '제목'}}},
        ):
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                validate_package_keys(mapping, report)

    def test_utf8_validation_before_output(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'out'
            with self.assertRaises(UnicodeEncodeError):
                build({'example.demo': {'package': {'title': '\ud800'}}}, out)
            self.assertFalse(out.exists())

if __name__=='__main__': unittest.main()

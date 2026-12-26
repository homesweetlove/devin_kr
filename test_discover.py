import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from discover import scan, read_json


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.app = self.root / 'resources' / 'app'
        self.app.mkdir(parents=True)

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding='utf-8')

    def test_bad_product_and_one_bad_bundle_do_not_hide_valid_resources(self):
        self.write(self.app / 'product.json', None)
        folder = self.app / 'extensions' / 'sample'
        self.write(folder / 'package.json', {'publisher': 'example', 'name': 'sample'})
        self.write(folder / 'package.nls.json', {'name': 'Name'})
        self.write(folder / 'l10n' / 'bundle.l10n.json', [])
        report = scan(self.root)
        self.assertEqual(report['extensions']['example.sample']['package.nls.json'], {'name': 'Name'})

    def test_bad_manifest_does_not_hide_other_extension(self):
        self.write(self.app / 'extensions' / 'bad' / 'package.json', {'publisher': [], 'name': 'bad'})
        folder = self.app / 'extensions' / 'good'
        self.write(folder / 'package.json', {'publisher': 'example', 'name': 'good'})
        self.write(folder / 'package.nls.json', {'name': 'Name'})
        self.assertEqual(list(scan(self.root)['extensions']), ['example.good'])

    def test_malformed_resource_does_not_hide_valid_resource(self):
        folder = self.app / 'extensions' / 'good'
        self.write(folder / 'package.json', {'publisher': 'example', 'name': 'good'})
        self.write(folder / 'package.nls.json', {'title': 'Title'})
        bundle = folder / 'l10n' / 'bundle.l10n.json'
        bundle.parent.mkdir()
        bundle.write_bytes(b'not json')
        self.assertIn('example.good', scan(self.root)['extensions'])

    def test_missing_root(self):
        self.assertIsNone(scan(self.root / 'missing'))

    def test_size_limit(self):
        path = self.root / 'large.json'
        path.write_bytes(b'{}')
        with patch('discover.MAX_JSON_BYTES', 1):
            with self.assertRaises(ValueError):
                read_json(path)

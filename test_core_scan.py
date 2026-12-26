import json
import tempfile
import unittest
from pathlib import Path

from core_scan import extract, read_array


class CoreScanTest(unittest.TestCase):
    def test_select_and_preserve_alignment(self):
        keys = [
            ['vs/editor', ['one', 'two', 'three']],
            ['vs/devin/chat', ['open', 'new']],
            ['vs/other', ['one']],
        ]
        messages = ['Hello', 'Open Devin', 'Goodbye', 'Open session', 'New session', ' Other ']
        result = extract(keys, messages, ['devin'])
        self.assertEqual(result['total_messages'], 6)
        self.assertEqual(result['selected_messages'], 3)
        self.assertEqual(result['modules']['vs/editor'], [{'key': 'two', 'message': 'Open Devin'}])
        self.assertEqual(result['modules']['vs/devin/chat'][1]['message'], 'New session')
        self.assertNotIn('vs/other', result['modules'])

    def test_mismatched_lengths(self):
        for messages in ([], ['first', 'extra']):
            with self.subTest(messages=messages), self.assertRaises(ValueError):
                extract([['module', ['key']]], messages, ['module'])

    def test_invalid_shape(self):
        with self.assertRaises(ValueError):
            extract([['module', {'key': 'value'}]], ['message'], ['module'])
        with self.assertRaises(ValueError):
            extract([['module', ['key']]], [None], ['module'])

    def test_preserves_duplicate_keys_for_later_review(self):
        value = extract([['devin', ['title', 'title']]], ['First', 'Second'], ['DEVIN'])
        self.assertEqual(len(value['modules']['devin']), 2)

    def test_read_array_and_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            root = folder / 'installation'
            root.mkdir()
            good = root / 'keys.json'
            good.write_text(json.dumps([['module', ['key']]]), encoding='utf-8')
            self.assertEqual(read_array(good, root), [['module', ['key']]])
            external = folder / 'external.json'
            external.write_text('[]')
            with self.assertRaises(ValueError):
                read_array(external, root)

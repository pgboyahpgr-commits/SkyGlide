import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.review_change import review


class ChangeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root / 'sample.py'
        self.before = b'out = 3\r\nassert out == 4\r\n'
        self.file.write_bytes(self.before)
        self.proposal = json.dumps(dict(before='out = 3', after='out = 4'))
        for args in [['init', '-q'], ['add', 'sample.py']]:
            subprocess.run(['git', *args], cwd=self.root, check=True)

    def test_cancel_then_apply(self):
        args = self.root, 'sample.py', self.proposal, [sys.executable, 'sample.py']
        self.assertFalse(review(*args, confirm=lambda _: 'yes'))
        self.assertEqual(self.file.read_bytes(), self.before)
        self.assertTrue(review(*args, confirm=lambda _: 'APPLY'))
        self.assertEqual(self.file.read_bytes(), self.before.replace(b'3', b'4'))

    def test_rollback(self):
        with self.assertRaises(subprocess.CalledProcessError):
            review(self.root, 'sample.py', self.proposal, [sys.executable, '-c', 'raise SystemExit(1)'], lambda _: 'APPLY')
        self.assertEqual(self.file.read_bytes(), self.before)

    def test_no_paths_commands_or_stale_overwrites(self):
        for name, proposal in [('../sample.py', self.proposal), ('sample.py', '{"run":"no"}'),
                               ('sample.py', '{"before":"out","after":"result"}'),
                               ('sample.py', '{"before":"out = 3","after":"\\u202e"}')]:
            with self.assertRaises(ValueError):
                review(self.root, name, proposal, [], lambda _: 'APPLY')

        def concurrent(_):
            self.file.write_bytes(b'new work')
            return 'APPLY'

        with self.assertRaises(ValueError):
            review(self.root, 'sample.py', self.proposal, [], concurrent)
        self.assertEqual(self.file.read_bytes(), b'new work')

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.name == 'nt', 'Windows launcher')
class StartTest(unittest.TestCase):
    def setUp(self):
        self.repo = Path(__file__).resolve().parent
        self.temp = tempfile.TemporaryDirectory(prefix='devin-kr-test-', dir=self.repo)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'Mock Devin'
        app = self.root / 'resources' / 'app'
        app.mkdir(parents=True)
        (app / 'product.json').write_text('{}', encoding='utf-8')
        self.cli = self.root / 'bin' / 'devin.cmd'
        self.cli.parent.mkdir()
        self.cli.write_text('@echo off\necho ARG1=%~1\necho ARG2=%~2\nexit /b 0\n', encoding='ascii')

    def run_launcher(self, operation, root=None):
        return subprocess.run(
            ['cmd.exe', '/d', '/c', 'start.cmd', operation, str(root or self.root)],
            cwd=self.repo, capture_output=True, text=True, timeout=30,
        )

    def test_install(self):
        result = self.run_launcher('--install')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ARG1=--install-extension', result.stdout)
        self.assertIn('ARG2=MS-CEINTL.vscode-language-pack-ko', result.stdout)

    def test_remove(self):
        result = self.run_launcher('--remove')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ARG1=--uninstall-extension', result.stdout)

    def test_missing_install(self):
        result = self.run_launcher('--install', self.root / 'missing')
        self.assertEqual(result.returncode, 1)
        self.assertIn('Could not find', result.stdout)

    def test_cli_failure(self):
        self.cli.write_text('@echo off\nexit /b 7\n', encoding='ascii')
        result = self.run_launcher('--install')
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)

    def test_actual_desktop_cli_name_prioritized(self):
        desktop = self.cli.with_name('devin-desktop.cmd')
        desktop.write_text('@echo off\necho DESKTOP_CLI\nexit /b 0\n', encoding='ascii')
        result = self.run_launcher('--install')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('DESKTOP_CLI', result.stdout)
        self.assertNotIn('ARG1=', result.stdout)

    def test_desktop_cli_in_nested_app_bin(self):
        desktop = self.root / 'resources' / 'app' / 'bin' / 'devin-desktop.cmd'
        desktop.parent.mkdir()
        self.cli.rename(desktop)
        result = self.run_launcher('--install')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('ARG1=--install-extension', result.stdout)

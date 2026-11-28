from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LauncherTests(unittest.TestCase):
    def test_list_and_forward_help(self):
        for args,expected in (([], 'build_demo_evidence'),(['run_isodata','--help'],'--theta-s')):
            result=subprocess.run([sys.executable,'-m','scripts',*args],cwd=ROOT,capture_output=True,encoding='utf-8',timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn(expected,result.stdout)

    def test_unknown_tool_is_rejected(self):
        result=subprocess.run([sys.executable,'-m','scripts','unknown_tool'],cwd=ROOT,capture_output=True,timeout=30)
        self.assertEqual(result.returncode,2)

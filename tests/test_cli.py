import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from termcontrast import cli


GOOD = "[colors.primary]\nbackground = \"#0b0e14\"\nforeground = \"#e6e6e6\"\n[colors.normal]\nred = \"#ff6b6b\"\n"
BAD = "[colors.primary]\nbackground = \"#0b0e14\"\nforeground = \"#e6e6e6\"\n[colors.normal]\nred = \"#101010\"\n"


class CliTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.good = self.write("good.toml", GOOD)
        self.bad = self.write("bad.toml", BAD)

    def write(self, name, text):
        path = os.path.join(self.root, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_good_scheme_exits_zero(self):
        code, out, _ = self.run_cli([self.good])
        self.assertEqual(code, 0)
        self.assertIn("0 below 3.0:1", out)

    def test_bad_scheme_fails_with_check(self):
        code, _, _ = self.run_cli([self.bad, "--check"])
        self.assertEqual(code, 1)

    def test_bad_scheme_without_check_exits_zero(self):
        code, _, _ = self.run_cli([self.bad])
        self.assertEqual(code, 0)

    def test_json_shape(self):
        code, out, _ = self.run_cli([self.good, "--json"])
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["schemes"], 1)
        self.assertEqual(payload["schemes"][0]["background"], "#0b0e14")

    def test_unreadable_file_exits_two(self):
        code, _, err = self.run_cli([os.path.join(self.root, "missing.toml")])
        self.assertEqual(code, 2)
        self.assertIn("terminal-contrast:", err)

    def test_min_ratio_option(self):
        code, out, _ = self.run_cli([self.good, "--min-ratio", "20"])
        self.assertIn("below", out)

    def test_version_exits_zero(self):
        with self.assertRaises(SystemExit) as caught:
            self.run_cli(["--version"])
        self.assertEqual(caught.exception.code, 0)


if __name__ == "__main__":
    unittest.main()

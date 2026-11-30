import json
import os
import plistlib
import shutil
import tempfile
import unittest

from termcontrast import parse


ITERM = {
    "Background Color": {"Red Component": 0.1, "Green Component": 0.1, "Blue Component": 0.1},
    "Foreground Color": {"Red Component": 0.9, "Green Component": 0.9, "Blue Component": 0.9},
    "Ansi 0 Color": {"Red Component": 0.0, "Green Component": 0.0, "Blue Component": 0.0},
    "Ansi 1 Color": {"Red Component": 1.0, "Green Component": 0.0, "Blue Component": 0.0},
}


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def write(self, name, data, binary=False):
        path = os.path.join(self.root, name)
        mode = "wb" if binary else "w"
        with open(path, mode) as handle:
            handle.write(data)
        return path

    def test_iterm(self):
        path = os.path.join(self.root, "scheme.itermcolors")
        with open(path, "wb") as handle:
            plistlib.dump(ITERM, handle)
        scheme = parse.load_scheme(path)
        self.assertEqual(scheme.background, (26, 26, 26))
        self.assertEqual(scheme.colours["red"], (255, 0, 0))

    def test_alacritty(self):
        path = self.write(
            "a.toml",
            "[colors.primary]\nbackground = \"#101010\"\nforeground = \"#eeeeee\"\n"
            "[colors.normal]\nred = \"#ff0000\"\n[colors.bright]\nred = \"#ff8888\"\n",
        )
        scheme = parse.load_scheme(path)
        self.assertEqual(scheme.background, (16, 16, 16))
        self.assertEqual(scheme.colours["red"], (255, 0, 0))
        self.assertEqual(scheme.colours["bright red"], (255, 136, 136))

    def test_windows_terminal(self):
        path = self.write(
            "wt.json",
            json.dumps({"name": "Mine", "background": "#000000", "foreground": "#ffffff", "black": "#000000", "red": "#ff0000"}),
        )
        scheme = parse.load_scheme(path)
        self.assertEqual(scheme.name, "Mine")
        self.assertEqual(scheme.colours["red"], (255, 0, 0))

    def test_generic_json_list(self):
        path = self.write(
            "list.json",
            json.dumps({"background": "#000000", "foreground": "#ffffff", "colors": ["#000000", "#ff0000", "#00ff00"]}),
        )
        scheme = parse.load_scheme(path)
        self.assertEqual(scheme.colours["red"], (255, 0, 0))
        self.assertEqual(scheme.colours["green"], (0, 255, 0))

    def test_unknown_format(self):
        path = self.write("notes.txt", "just text")
        with self.assertRaises(parse.ColourError):
            parse.load_scheme(path)

    def test_missing_file(self):
        with self.assertRaises(parse.ColourError):
            parse.load_scheme(os.path.join(self.root, "nope.toml"))


if __name__ == "__main__":
    unittest.main()

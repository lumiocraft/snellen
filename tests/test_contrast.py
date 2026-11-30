import unittest

from termcontrast import contrast


class ContrastTests(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(contrast.contrast_ratio((0, 0, 0), (255, 255, 255)), 21.0, places=2)

    def test_same_colour_is_1(self):
        self.assertAlmostEqual(contrast.contrast_ratio((18, 52, 86), (18, 52, 86)), 1.0, places=2)

    def test_ratio_is_symmetric(self):
        first, second = (255, 0, 0), (20, 20, 20)
        self.assertAlmostEqual(
            contrast.contrast_ratio(first, second), contrast.contrast_ratio(second, first), places=6
        )

    def test_parse_hex_variants(self):
        self.assertEqual(contrast.parse_hex("#fff"), (255, 255, 255))
        self.assertEqual(contrast.parse_hex("1d1f21"), (29, 31, 33))
        self.assertEqual(contrast.parse_hex("#aabbccdd"), (170, 187, 204))

    def test_bad_hex(self):
        with self.assertRaises(contrast.ColourError):
            contrast.parse_hex("#12345")

    def test_to_hex(self):
        self.assertEqual(contrast.to_hex((1, 2, 3)), "#010203")


if __name__ == "__main__":
    unittest.main()

import unittest

from termcontrast import check
from termcontrast.parse import Scheme


def scheme(background, foreground, colours):
    return Scheme(name="test", background=background, foreground=foreground, colours=colours)


class CheckTests(unittest.TestCase):
    def test_readable_scheme_has_no_failures(self):
        result = check.evaluate(scheme((10, 10, 10), (240, 240, 240), {"red": (255, 120, 120)}))
        self.assertEqual(result.failures, [])
        self.assertEqual(result.warnings, [])

    def test_low_contrast_colour_fails(self):
        result = check.evaluate(scheme((10, 10, 10), (240, 240, 240), {"red": (30, 20, 20)}))
        self.assertEqual([reading.name for reading in result.failures], ["red"])

    def test_between_three_and_four_and_a_half_warns(self):
        result = check.evaluate(scheme((0, 0, 0), (255, 255, 255), {"grey": (90, 90, 90)}))
        self.assertEqual([reading.name for reading in result.warnings], ["grey"])

    def test_black_on_background_is_only_a_warning(self):
        result = check.evaluate(scheme((10, 10, 10), (240, 240, 240), {"black": (10, 10, 10)}))
        self.assertEqual(result.failures, [])

    def test_indistinguishable_colours_are_reported(self):
        result = check.evaluate(scheme((0, 0, 0), (255, 255, 255), {"red": (200, 60, 60), "bright red": (202, 62, 62)}))
        self.assertTrue(any("hard to tell apart" in issue for issue in result.issues))

    def test_missing_background(self):
        result = check.evaluate(Scheme(name="broken"))
        self.assertIn("no background colour", result.issues)

    def test_readings_sorted_worst_first(self):
        result = check.evaluate(scheme((0, 0, 0), (255, 255, 255), {"dim": (40, 40, 40), "bright": (250, 250, 250)}))
        self.assertEqual(result.readings[0].name, "dim")


if __name__ == "__main__":
    unittest.main()

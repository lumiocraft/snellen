"""Judge a colour scheme by how readable it is."""

from dataclasses import dataclass, field

from .contrast import contrast_ratio, to_hex

# WCAG: 4.5:1 for normal text, 3:1 for large text and interface parts.
TEXT_RATIO = 4.5
LARGE_RATIO = 3.0
DISTINCT_DISTANCE = 25  # Euclidean distance in RGB, out of 441


@dataclass
class Reading:
    name: str
    colour: tuple
    ratio: float
    level: str = "ok"

    def as_dict(self):
        return {"name": self.name, "hex": to_hex(self.colour), "ratio": round(self.ratio, 2), "level": self.level}


@dataclass
class Result:
    scheme: str
    background: str = ""
    readings: list = field(default_factory=list)
    issues: list = field(default_factory=list)

    def as_dict(self):
        return {
            "scheme": self.scheme,
            "background": self.background,
            "readings": [reading.as_dict() for reading in self.readings],
            "issues": self.issues,
        }

    @property
    def failures(self):
        return [reading for reading in self.readings if reading.level == "error"]

    @property
    def warnings(self):
        return [reading for reading in self.readings if reading.level == "warning"]


def _level(ratio, min_ratio):
    if ratio < LARGE_RATIO:
        return "error"
    if ratio < min_ratio:
        return "warning"
    return "ok"


def evaluate(scheme, min_ratio=TEXT_RATIO):
    result = Result(scheme=scheme.name)
    problems = scheme.problems()
    for problem in problems:
        result.issues.append(problem)
    if scheme.background is None:
        return result
    result.background = to_hex(scheme.background)

    if scheme.foreground is not None:
        ratio = contrast_ratio(scheme.foreground, scheme.background)
        result.readings.append(Reading("foreground", scheme.foreground, ratio, _level(ratio, min_ratio)))

    for name, colour in scheme.colours.items():
        ratio = contrast_ratio(colour, scheme.background)
        level = _level(ratio, min_ratio)
        if name == "black" and level == "error":
            # ANSI black sitting on the background is normal in dark schemes.
            level = "warning"
        result.readings.append(Reading(name, colour, ratio, level))

    if scheme.cursor is not None:
        ratio = contrast_ratio(scheme.cursor, scheme.background)
        level = "warning" if ratio < LARGE_RATIO else "ok"
        result.readings.append(Reading("cursor", scheme.cursor, ratio, level))

    names = list(scheme.colours)
    for index, first in enumerate(names):
        for second in names[index + 1 :]:
            distance = sum(
                (a - b) ** 2 for a, b in zip(scheme.colours[first], scheme.colours[second])
            ) ** 0.5
            if distance < DISTINCT_DISTANCE:
                result.issues.append(
                    "%s and %s are hard to tell apart (%s / %s)"
                    % (first, second, to_hex(scheme.colours[first]), to_hex(scheme.colours[second]))
                )
    result.readings.sort(key=lambda reading: reading.ratio)
    return result

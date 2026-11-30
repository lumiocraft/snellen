"""WCAG contrast maths and colour parsing."""

import re

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


class ColourError(Exception):
    pass


def parse_hex(value):
    """Return (r, g, b) 0-255 from #abc, #aabbcc or #aabbccdd."""
    text = (value or "").strip()
    match = HEX_RE.match(text)
    if not match:
        raise ColourError("not a hex colour: %r" % value)
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(character * 2 for character in digits)
    if len(digits) == 8:
        digits = digits[:6]
    return tuple(int(digits[index : index + 2], 16) for index in (0, 2, 4))


def to_hex(colour):
    return "#%02x%02x%02x" % colour


def relative_luminance(colour):
    channels = []
    for value in colour:
        channel = value / 255.0
        channels.append(channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4)
    red, green, blue = channels
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first, second):
    """WCAG contrast ratio between two (r, g, b) colours, from 1 to 21."""
    light = relative_luminance(first)
    dark = relative_luminance(second)
    if light < dark:
        light, dark = dark, light
    return (light + 0.05) / (dark + 0.05)


def mix(colour, other, amount):
    return tuple(round(value + (other_value - value) * amount) for value, other_value in zip(colour, other))

"""Read colour schemes from the formats people actually keep them in."""

import json
import os
import plistlib
import re
from dataclasses import dataclass, field

from .contrast import ColourError, parse_hex

ANSI_NAMES = [
    "black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
    "bright black", "bright red", "bright green", "bright yellow",
    "bright blue", "bright magenta", "bright cyan", "bright white",
]
ITERM_KEY = re.compile(r"^Ansi (\d+) Color$")


@dataclass
class Scheme:
    name: str
    background: tuple = None
    foreground: tuple = None
    colours: dict = field(default_factory=dict)
    cursor: tuple = None
    source: str = ""

    def problems(self):
        issues = []
        if self.background is None:
            issues.append("no background colour")
        if self.foreground is None:
            issues.append("no foreground colour")
        return issues


def _from_iterm(path):
    with open(path, "rb") as handle:
        payload = plistlib.load(handle)
    scheme = Scheme(name=os.path.basename(path), source=path)
    for key, value in payload.items():
        if not isinstance(value, dict):
            continue
        try:
            colour = tuple(
                round(float(value[component]) * 255)
                for component in ("Red Component", "Green Component", "Blue Component")
            )
        except (KeyError, TypeError, ValueError):
            continue
        if key == "Background Color":
            scheme.background = colour
        elif key == "Foreground Color":
            scheme.foreground = colour
        elif key == "Cursor Color":
            scheme.cursor = colour
        else:
            match = ITERM_KEY.match(key)
            if match:
                index = int(match.group(1))
                if 0 <= index < len(ANSI_NAMES):
                    scheme.colours[ANSI_NAMES[index]] = colour
    return scheme


def _from_windows_terminal(path):
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if isinstance(payload.get("schemes"), list) and payload["schemes"]:
        payload = payload["schemes"][0]
    scheme = Scheme(name=payload.get("name") or os.path.basename(path), source=path)
    scheme.background = parse_hex(payload["background"]) if "background" in payload else None
    scheme.foreground = parse_hex(payload["foreground"]) if "foreground" in payload else None
    scheme.cursor = parse_hex(payload["cursorColor"]) if "cursorColor" in payload else None
    for name in ANSI_NAMES:
        if name in payload:
            scheme.colours[name] = parse_hex(payload[name])
    return scheme


def _from_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    scheme = Scheme(name=payload.get("name") or os.path.basename(path), source=path)
    for key, attribute in (("background", "background"), ("foreground", "foreground"), ("cursor", "cursor")):
        if key in payload:
            setattr(scheme, attribute, parse_hex(payload[key]))
    colours = payload.get("colors") or payload.get("colours") or []
    if isinstance(colours, list):
        for index, value in enumerate(colours[: len(ANSI_NAMES)]):
            scheme.colours[ANSI_NAMES[index]] = parse_hex(value)
    elif isinstance(colours, dict):
        for name, value in colours.items():
            scheme.colours[name.lower()] = parse_hex(value)
    return scheme


def _from_alacritty(path):
    scheme = Scheme(name=os.path.basename(path), source=path)
    section = None
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("[") and stripped.endswith("]"):
                section = stripped[1:-1].strip()
                continue
            match = re.match(r'^([A-Za-z0-9_]+)\s*=\s*"?([^"#]*#[0-9a-fA-F]{3,8})"?', stripped)
            if not match or section is None:
                continue
            key, value = match.group(1), match.group(2).strip()
            if section == "colors.primary":
                if key == "background":
                    scheme.background = parse_hex(value)
                elif key == "foreground":
                    scheme.foreground = parse_hex(value)
            elif section in ("colors.normal", "colors.bright"):
                prefix = "" if section == "colors.normal" else "bright "
                scheme.colours[prefix + key] = parse_hex(value)
    return scheme


def load_scheme(path):
    """Guess the format from the file and return a Scheme."""
    lower = path.lower()
    try:
        if lower.endswith(".itermcolors") or lower.endswith(".plist"):
            return _from_iterm(path)
        if lower.endswith(".toml"):
            return _from_alacritty(path)
        if lower.endswith(".json"):
            with open(path, "r", encoding="utf-8") as handle:
                head = handle.read(400)
            windows_like = '"schemes"' in head or ('"background"' in head and '"black"' in head)
            return _from_windows_terminal(path) if windows_like else _from_json(path)
    except (OSError, ValueError, ColourError, plistlib.InvalidFileException) as error:
        raise ColourError("cannot read %s: %s" % (path, error))
    raise ColourError("unknown scheme format: %s (expected .itermcolors, .plist, .toml or .json)" % path)

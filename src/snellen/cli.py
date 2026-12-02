"""Command line entry point."""

import argparse
import sys

from . import __version__
from .check import TEXT_RATIO, evaluate
from .contrast import ColourError
from .parse import load_scheme
from .report import render_json, render_text

DESCRIPTION = "Check a terminal colour scheme for readable contrast (WCAG)."
EPILOG = """exit codes:
  0  every colour is readable, or --check was not given
  1  a colour falls below 3:1 and --check was given
  2  a scheme could not be read
"""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="snellen",
        description=DESCRIPTION,
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("schemes", nargs="+", help=".itermcolors, .plist, .toml (Alacritty) or .json (Windows Terminal) files")
    parser.add_argument("--min-ratio", type=float, default=TEXT_RATIO, metavar="R", help="warn below this ratio (default %.1f)" % TEXT_RATIO)
    parser.add_argument("--check", action="store_true", help="exit 1 when a colour falls below 3:1")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--quiet", action="store_true", help="only print schemes with problems")
    parser.add_argument("--version", action="version", version="snellen " + __version__)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    results = []
    unreadable = 0
    for path in args.schemes:
        try:
            scheme = load_scheme(path)
        except ColourError as error:
            sys.stderr.write("snellen: %s\n" % error)
            unreadable += 1
            continue
        if not scheme.colours:
            sys.stderr.write("snellen: %s: no ANSI colours found (JSON needs a Windows Terminal layout or a 'colors' list or map)\n" % path)
            unreadable += 1
            continue
        results.append(evaluate(scheme, min_ratio=args.min_ratio))

    if not results:
        return 2
    if args.json:
        print(render_json(results, __version__))
    else:
        print(render_text(results, quiet=args.quiet))

    if unreadable:
        return 2
    if args.check and any(result.failures for result in results):
        return 1
    return 0

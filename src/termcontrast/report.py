"""Text and JSON rendering."""

import json


def render_text(results, quiet=False):
    lines = []
    for result in results:
        if not result.readings and not result.issues:
            if not quiet:
                lines.append("%s  no colours found" % result.scheme)
            continue
        if quiet and not result.failures and not result.warnings and not result.issues:
            continue
        lines.append("%s  background %s" % (result.scheme, result.background or "?"))
        for reading in result.readings:
            marker = {"ok": "  ", "warning": "! ", "error": "x "}[reading.level]
            lines.append("  %s%-16s %-9s %5.2f:1" % (marker, reading.name, "#%02x%02x%02x" % reading.colour, reading.ratio))
        for issue in result.issues:
            lines.append("  ! %s" % issue)
        lines.append("")
    total_failures = sum(len(result.failures) for result in results)
    total_warnings = sum(len(result.warnings) for result in results)
    lines.append(
        "%d scheme%s checked: %d below %.1f:1 (fail), %d between %.1f:1 and %.1f:1 (warn)"
        % (
            len(results),
            "" if len(results) == 1 else "s",
            total_failures,
            3.0,
            total_warnings,
            3.0,
            4.5,
        )
    )
    return "\n".join(lines)


def render_json(results, version):
    return json.dumps(
        {
            "version": version,
            "schemes": [result.as_dict() for result in results],
            "summary": {
                "schemes": len(results),
                "failures": sum(len(result.failures) for result in results),
                "warnings": sum(len(result.warnings) for result in results),
            },
        },
        indent=2,
    )

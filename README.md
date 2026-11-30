# terminal-contrast

Check a terminal colour scheme for readable contrast.

A colour scheme can look great in a screenshot and still make `git diff` unreadable: dark red on a dark background, grey comments at 2:1, green and cyan you cannot tell apart. `terminal-contrast` reads the scheme you already use (iTerm2, Windows Terminal, Alacritty or plain JSON), computes the WCAG contrast ratio of every colour against the background, and tells you which ones will cost you.

No dependencies. It reads `.itermcolors` plists, Windows Terminal JSON, Alacritty TOML and generic JSON palettes.

![terminal-contrast checking two real colour schemes](docs/terminal.png)

The screenshot is a real run over the Alacritty and Windows Terminal schemes in `examples/`: 2 colours below 3.0:1, 3 between 3.0:1 and 4.5:1.

## Install

```sh
python3 -m pip install git+https://github.com/lumiocraft/lumio-terminal-contrast
```

Or from a checkout:

```sh
PYTHONPATH=src python3 -m termcontrast my-scheme.itermcolors
```

Python 3.8 or newer.

## Use

```sh
terminal-contrast ~/dotfiles/alacritty.toml
terminal-contrast schemes/*.itermcolors --quiet
terminal-contrast scheme.json --check     # exit 1 when a colour falls below 3:1
terminal-contrast scheme.json --json
```

Real output for the two example schemes:

```
$ terminal-contrast examples/alacritty.toml examples/windows-terminal.json
alacritty.toml  background #1d1f21
  ! black            #1d1f21    1.00:1
  x red              #3a1d1d    1.08:1
  x bright black     #666666    2.88:1
  ! bright red       #cc6666    4.46:1
    blue             #81a2be    6.18:1
    magenta          #b294bb    6.18:1
    bright magenta   #c9a9d1    7.94:1
    cyan             #8abeb7    7.97:1
    bright blue      #9bb8d3    8.02:1
    green            #b5bd68    8.22:1
    foreground       #c5c8c6    9.80:1
    white            #c5c8c6    9.80:1
    bright cyan      #a1d3cc   10.00:1
    yellow           #f0c674   10.26:1
    bright green     #d7e08a   11.75:1
    bright yellow    #f6d78b   11.82:1
    bright white     #eaeaea   13.74:1

Lumio Night  background #0b0e14
  ! black            #0b0e14    1.00:1
    red              #ff6b6b    6.96:1
    blue             #6aa9ff    8.03:1
    green            #8bd450   10.70:1
    cyan             #5ad4d4   10.86:1
    yellow           #ffd166   13.40:1
    foreground       #e6e6e6   15.48:1
    white            #e6e6e6   15.48:1
    cursor           #e6e6e6   15.48:1

2 schemes checked: 2 below 3.0:1 (fail), 3 between 3.0:1 and 4.5:1 (warn)
```

`x` is below 3:1, which fails even for large text. `!` is between 3:1 and 4.5:1: readable for a heading, not for code.

Run over the 1127 schemes in [mbadolato/iTerm2-Color-Schemes](https://github.com/mbadolato/iTerm2-Color-Schemes) in about three seconds:

```
1127 schemes checked: 1589 below 3.0:1 (fail), 2511 between 3.0:1 and 4.5:1 (warn)
```

## What it checks

- **Every colour against the background**: foreground and all 16 ANSI colours, with the WCAG ratio.
- **Two levels**: below 3:1 is a failure (not even large text), between 3:1 and 4.5:1 is a warning (fine for headings, not body text).
- **Colours that look the same**: pairs closer than 25 in RGB distance are reported, because `green` and `cyan` you cannot separate are worse than either being dim.
- **Cursor** against the background, as a warning below 3:1.
- **ANSI black** is only a warning when it sits on the background, since that is normal in dark schemes.

## Formats

| File | Format |
| --- | --- |
| `.itermcolors`, `.plist` | iTerm2 colour preset (XML plist) |
| `.toml` | Alacritty `[colors.primary]`, `[colors.normal]`, `[colors.bright]` |
| `.json` with `background`/`black` keys | Windows Terminal scheme, including the `schemes` array form |
| `.json` with `colors` list or map | generic palette |

## Options

| Option | What it does |
| --- | --- |
| `--min-ratio R` | warn below this ratio (default 4.5) |
| `--check` | exit 1 when a colour falls below 3:1 |
| `--json` | print the full report as JSON |
| `--quiet` | only print schemes with problems |
| `--version` | print the version |

## JSON output

```json
{
  "version": "0.1.0",
  "schemes": [
    {
      "scheme": "Lumio Night",
      "background": "#0b0e14",
      "readings": [
        { "name": "black", "hex": "#0b0e14", "ratio": 1.0, "level": "warning" },
        { "name": "red", "hex": "#ff6b6b", "ratio": 6.96, "level": "ok" }
      ],
      "issues": ["black and bright black are hard to tell apart (#0b0e14 / #4b5263)"]
    }
  ],
  "summary": { "schemes": 1, "failures": 0, "warnings": 1 }
}
```

The real output lists every reading; this is shortened.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | every colour is readable, or `--check` was not given |
| 1 | a colour falls below 3:1 and `--check` was given |
| 2 | a scheme could not be read |

## CI

```yaml
- name: Keep the scheme readable
  run: |
    pip install git+https://github.com/lumiocraft/lumio-terminal-contrast
    terminal-contrast dotfiles/alacritty.toml --check
```

## Limits

- WCAG contrast is about luminance, not aesthetics. A scheme can pass every ratio and still be unpleasant; this tool only reports what is hard to read.
- Transparency, gradients and font weight are not considered, because the files do not carry them.
- Only the 16 ANSI colours and the named primary colours are read. Themes that colour by escape sequence at runtime are out of scope.
- Distance between two colours uses plain RGB, which approximates how different they look but is not a full perceptual model.

## Tests

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

26 tests, standard library `unittest`, no network.

## License

MIT

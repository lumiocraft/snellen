# snellen

Check a terminal colour scheme for readable contrast.

A colour scheme can look great in a screenshot and still make `git diff` unreadable: dark red on a dark background, grey comments at 2:1, green and cyan you cannot tell apart. `snellen` reads the scheme you already use (iTerm2, Windows Terminal, Alacritty or plain JSON), computes the WCAG contrast ratio of every colour against the background, and tells you which ones will cost you.

No dependencies. It reads `.itermcolors` plists, Windows Terminal JSON, Alacritty TOML and generic JSON palettes.

**1. The input**: a scheme with one deliberate mistake, a nearly invisible red

![alacritty.toml with a dark red on a dark background](docs/step1-scheme.png)

**2. Check it**

![snellen listing every colour with its contrast ratio](docs/step2-run.png)

**3. Fail the build**

![exit code 1 with --check](docs/step3-check.png)



## Start here

1. Install it:

   ```sh
   python3 -m pip install git+https://github.com/lumiocraft/snellen
   ```

2. Check a scheme:

   ```sh
   snellen ~/dotfiles/alacritty.toml
   ```

3. It reports the contrast of every colour pair in the scheme. `--check` exits 1 when one falls below 3:1, which is what makes it usable in CI.

## Install

```sh
python3 -m pip install git+https://github.com/lumiocraft/snellen
```

Or from a checkout:

```sh
PYTHONPATH=src python3 -m snellen my-scheme.itermcolors
```

Python 3.10 or newer (the versions CI tests).

## Use

```sh
snellen ~/dotfiles/alacritty.toml
snellen schemes/*.itermcolors --quiet
snellen scheme.json --check     # exit 1 when a colour falls below 3:1
snellen scheme.json --json
```

Real output for the two example schemes:

```
$ snellen examples/alacritty.toml examples/windows-terminal.json
alacritty.toml  background #1e1a17
  ! black            #1e1a17    1.00:1
  x red              #3a1d1d    1.13:1
  ! bright black     #666666    3.01:1
    bright red       #cc6666    4.66:1
    blue             #7f95a3    5.54:1
    magenta          #b5928f    6.15:1
    bright magenta   #cca9a4    8.05:1
    cyan             #8abeb7    8.34:1
    bright blue      #a3b8c2    8.39:1
    green            #b5bd68    8.59:1
    foreground       #c5c8c6   10.25:1
    white            #c5c8c6   10.25:1
    bright cyan      #a1d3cc   10.45:1
    yellow           #f0c674   10.73:1
    bright green     #d7e08a   12.28:1
    bright yellow    #f6d78b   12.35:1
    bright white     #eaeaea   14.36:1

Warm Night  background #1c1613
  ! black            #1c1613    1.00:1
    blue             #7f95a3    5.73:1
    red              #ff6b6b    6.45:1
    green            #8bd450    9.91:1
    cyan             #5ad4d4   10.06:1
    yellow           #ffd166   12.41:1
    foreground       #e6e6e6   14.34:1
    white            #e6e6e6   14.34:1
    cursor           #e6e6e6   14.34:1

2 schemes checked: 1 below 3.0:1 (fail), 3 between 3.0:1 and 4.5:1 (warn)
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
      "scheme": "Warm Night",
      "background": "#1c1613",
      "readings": [
        { "name": "black", "hex": "#1c1613", "ratio": 1.0, "level": "warning" },
        { "name": "blue", "hex": "#7f95a3", "ratio": 5.73, "level": "ok" }
      ],
      "issues": []
    }
  ],
  "summary": {"schemes": 1, "failures": 0, "warnings": 1}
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
    pip install git+https://github.com/lumiocraft/snellen
    snellen dotfiles/alacritty.toml --check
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

---

Made by Lumiocraft - https://github.com/lumiocraft

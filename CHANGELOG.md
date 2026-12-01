# Changelog

## 0.1.0 - 2026-11-30

First release.

- Read .itermcolors, .plist, .toml (Alacritty) and .json (Windows Terminal) schemes.
- Rate every colour's contrast against the background: fail below 3:1, warn between 3:1 and 4.5:1.
- `--check` exits 1 when a colour falls below 3:1, `--json` prints machine-readable results, `--quiet` only prints schemes with problems.

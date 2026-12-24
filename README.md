# Mana Fountain

An animated pixel-art skin for Winamp 5: an enchanted mana fountain set in dense, muted chrome with sapphire veins.

![Animated preview](dist/skin-apercu.gif)

*Preview drawn by the build script from the skin's own XML.*

## Install

1. Download a `.wal` file from the [latest release](../../releases/latest).
2. Double-click it and accept the prompts from Winamp and Windows.

| File | Width | Best for |
|---|---|---|
| `ManaFountain.wal` | 275 px | the original size |
| `ManaFountain-x2.wal` | 550 px | high-resolution screens |
| `ManaFountain-x3.wal` | 825 px | very large; the three windows need 1392 px of height |

The 2x and 3x versions multiply every pixel, so they stay sharp.

### On a Mac

Winamp skins do not run on macOS. [Mana Fountain for Mac](https://github.com/elisalien/mana-fountain-mac) is a standalone audio player with the same look: [download the app](https://github.com/elisalien/mana-fountain-mac/releases/latest/download/ManaFountain-Mac.zip) (macOS 11 or later).

## Controls

- **Moon medallion:** open files
- **Star circle:** shuffle
- **Three round gems:** equalizer window, playlist window, repeat (off, playlist, track)
- **Gem at the top left of the player:** main menu
- **Equalizer:** power gem on the left, presets dial on the right, preamp and ten bands

The playlist window can be made taller. Its text size comes from Winamp's own preferences.

## Status

Tested in Winamp 5.9.2 on Windows 11: playback, seek, volume, shuffle, repeat, equalizer power, preamp, first and last bands, and opening or closing the equalizer and playlist. The 3x version has not been run in Winamp yet.

There is no balance slider, no windowshade mode, and no skinned media library. The sample-rate display shows only the first two digits (44 for 44100 Hz).

## Build

Requires Python 3 with `numpy`, `Pillow` and `fonttools`, plus `bash`.

```sh
bash tools/make.sh build-tmp
```

This renders the art, cuts the bitmaps, builds the fonts, checks the XML and writes the three skins to `dist/`. If only the XML changed, `python tools/build.py` is enough.

- `tools/relief.py`, `tools/skin_v3.py`: renderer and composition
- `art/maquette-v4.aseprite`, `art/mana.gpl`: layered Aseprite source and 48-colour palette
- `skin/`: the skin itself

## Credits

Made with [Aseprite](https://www.aseprite.org/) and [Claude Code](https://claude.com/claude-code). The title font is built from the CC0 `pixel5x7` glyphs of the Aseprite AI Artist plugin.

## License

[MIT](LICENSE). The `pixel5x7` glyphs in `tools/pixel5x7.json` are CC0-1.0.

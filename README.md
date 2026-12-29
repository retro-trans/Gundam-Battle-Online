# Gundam Battle Online — translation project

An English fan translation of **Gundam Battle Online** for Sega Dreamcast. The supported disc is the Japanese release, **T13304M V1.006**, dated June 11, 2001.

## Contribute

Help proofread dialogue, check unit names or play through the Federation and Zeon campaigns. Late missions and endings need the most testing. Share findings on [Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Gundam-Battle-Online/issues). Include your patch version, faction, mission, steps to reproduce and a screenshot if possible.

## Play it

[Download the English patch v0.8.0](https://github.com/retro-trans/Gundam-Battle-Online/releases/tag/v0.8.0). This first release covers campaign and battle text, menus, movie captions, credits, lobby and Dream Passport screens.

### Apply

Open [Retro Trans for Windows](https://github.com/retro-trans/retro-trans-tools/releases/tag/v0.5.30), select **Automatic**, refresh the catalog and browse to the original CUE. Keep all five BIN tracks beside it. Choose **Latest**, select **GDI**, choose a new output folder and click **Patch**. Boot the new GDI in Flycast.

| Clean source | Full patch |
| --- | --- |
| Japan, T13304M V1.006, five BIN tracks and one CUE | [GBO-English-0.8.0.dcp](https://github.com/retro-trans/Gundam-Battle-Online/releases/download/v0.8.0/GBO-English-0.8.0.dcp) |

For manual installation, use the **DCP** tab with the same original CUE and the downloaded DCP. Choose GDI and a new output folder. The [Automatic manifest](https://github.com/retro-trans/Gundam-Battle-Online/releases/download/v0.8.0/DCP-AUTOMATIC.json) lists the required track sizes and SHA-256 hashes. See the [editing guide](docs/editing.md) for the separate developer workflow.

Back up your VMU first. A Zeon Stage 1 VMU save loaded during the latest test. Start from a cold boot. Compatibility with other saves and older emulator states is unverified.

## Check the translation

After extraction, run `python tools/check_battle_font.py` to check command, scout and warning text against their screen widths. For visual review, load Zeon Stage 1 and check the route warning, the last letter of “Resupply” and the spacing of the scout names in the unit list. The [testing notes](docs/debug_tools.md) describe optional replay tools.

## Translate it

Follow the [editing guide](docs/editing.md). Run `python tools/disc.py --extract`, edit an English value in [the translation files](work/translation/en), then run `python -X utf8 tools/build.py --write` and `python tools/test_disc.py`. Check the resulting screen in context before submitting changes.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English text, caption cues and artwork labels |
| [work/glossary](work/glossary) | Faction names and terminology |
| [tools](tools) | Disc reader, patch builder, text checks and test utilities |
| [docs](docs) | Editing instructions, coverage, test notes and change history |

## Using these tools

The tested build environment uses Windows, Python 3.11, Pillow, NumPy, pyxdelta 0.3.0, FFmpeg, ffprobe and Windows Arial fonts. See [setup and verification](docs/editing.md) for commands. Emulator binaries, fonts, source files from the disc and test images are excluded.

## Do not sell this

Supply your own copy of the game. Noncommercial forks, improvements and further translations are welcome with credit. The original tools use PolyForm Noncommercial 1.0.0. Translation contributions and documentation use CC BY-NC 4.0. See [the license and attribution requirements](LICENSE.md).

## Credits

| Role | Credit |
| --- | --- |
| Project lead | pow |
| AI assistance | OpenAI Codex for translation, editing, tooling and emulator checks |
| Testing and media tools | Flycast, FFmpeg, Pillow, NumPy and pyxdelta |
| Text rendering | Original RM04 game fonts, Arial Bold and Arial Narrow |

## Status

**v0.8.0 is the first public build.** It carries forward the tested 0.1.24 translation. Both campaigns reached Stage 1 in testing. The latest Zeon replay confirmed complete letter strokes, tighter unit names and a clear margin after “Resupply”. Both epilogues were previewed separately through the game decoder. Full campaign clears, live online play and physical Dreamcast playback remain unverified. Human proofreading is still needed.

See [translation coverage](docs/coverage.md) and the [changelog](docs/CHANGELOG.md).

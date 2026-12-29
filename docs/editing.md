# Building and reviewing the English patch

Use a Windows checkout with Python 3.11 and FFmpeg and ffprobe on PATH. The artwork and subtitle renderers use Arial Bold and Arial Narrow installed in the Windows Fonts directory. Capstone is optional for SH-4 inspection.

## Prepare a clean source

Run these commands in PowerShell from the repository root.

```powershell
python -m pip install Pillow numpy
python -m pip install --target work/deps pyxdelta==0.3.0
New-Item -ItemType Directory -Force work/output | Out-Null
```

Put your own Japanese V1.006 CUE and all five matching BIN files directly in `work/output/`. Keep the original filenames ending in `(Track 1).bin` through `(Track 5).bin`. The CUE must reference those names. Use one set only. Check the [expected hashes](coverage.md#source).

```powershell
python tools/disc.py --extract
```

Extraction checks track sizes and SHA-1 values, then writes 959 files and an inventory under the ignored `work/source/` directory.

## Edit and build

Choose an entry in [the English tables](../work/translation/en). For example, the command label at key `20e60` in [map.en.json](../work/translation/en/map.en.json) is “Resupply”. Keep IDs, format arguments, color controls and required line breaks intact. Check meaning against the source, edit for natural phrasing and character voice, then proofread the final screen. Use the [glossary](../work/glossary/game.json) for terminology.

```powershell
python -X utf8 tools/build.py
python tools/check_battle_font.py
python -X utf8 tools/build.py --write
python tools/test_disc.py
```

The preview checks string limits and control markers. The width check uses sample unit numbers and counts. The full build verifies each file delta against the intended bytes and creates the versioned DCP in `work/output/`. Keep the original disc there. The test command applies the current build, regenerates sector parity and checks the written files. Allow space for a second disc image, video cache and temporary files.

## Verify the result

Open the printed CUE in Flycast with volume at zero. For a browser and artwork check, substitute the printed CUE's parent folder for the example path below.

```powershell
python tools/check_browser.py "work/emulator/test-0.1.24-EXAMPLE"
python tools/strip_jp.py
```

The first command checks the edited browser files and writes decoded previews under `work/ui/`. The second checks English exports against the most recent full build. Run it before committing. Share only the English exports, original tools and documentation. Keep extracted scripts, disc files, patches, saves and emulator profiles local.

The [coverage notes](coverage.md) refer to local test evidence that is excluded from Git. The optional [debug tools](debug_tools.md) require a separately configured emulator and controller.

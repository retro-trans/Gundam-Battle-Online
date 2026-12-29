# Gundam Battle Online English preview

## Source

Dreamcast, Japan, GD-ROM 1 of 1. IP.BIN identifies T13304M V1.006 dated 2001-06-11. The data tracks start at LBA 45000 and 206124. Track 5 includes 225 stored pregap sectors. The original BIN/CUE set is read-only input. The 959 ISO files total 701,134,675 bytes. Each was checked against the original extent before patching.

| Track | SHA-1 |
| --- | --- |
| 1 | 6a17626a960764c426497c3a8cb4b793c2809ae2 |
| 2 | 9bbbf4ccfc62522b75dbaef65fcd946042f216d3 |
| 3 | bd4d4ddb6b26a0c81876ea534a5da8bd7f556257 |
| 4 | a11e0cde098df534faf5ab0385a500f03f43e484 |
| 5 | e61de6f5805aa050f9204ccbb491928c8e26f961 |

## Translation status for 0.1.24

| File | Records | Scope |
| --- | ---: | --- |
| DPETC/MESSAGE.INI | 790 | All nonempty browser messages, including chat, mail and connection dialogs |
| DPETC/NTP.DPS | 2 | Clock and time online |
| 2_DP.BIN | 77 | Chat events, IRC, registration, file details and browser status |
| DPTEX | 398 image regions | Browser controls, mail, chat, signup, settings, VMU, keyboard controls and terms icons |
| LOBBY | 136 image regions | Player counts, battle size, credentials, records, keyboard layouts and downloadable pilot and weapon cards |
| DPWWW | 8 GIFs | Home, Help and five navigation labels |
| TITLE00.PVM | 1 image region | English caption in title logo |
| 1ST_READ.BIN | 166 | Startup, VMU messages, suspension, resume, online auto-save and file dialogs |
| DCNET_T01.BIN | 193 | Pilot roster, formation, practice, resupply, fleet setup and skill menus |
| DCNET_E00.BIN | 92 | Emblem editor, designer biographies, samples and VMU dialogs |
| DCNET_E01.BIN | 41 | Mobile suit models, squad colors and VMU dialogs |
| DCNET_L00.BIN | 194 | Matchmaking, chat, lobby, connection, licenses, chat conduct and downloads |
| UMRESULT.PVM | 10 image regions | Stage scorecard, time, supplies and fleet counts |
| SKDEED.PVM | 3 image regions | Mission completion and pilot merit |
| HISPEDIT.PVM | 17 image regions | Emblem drawing tools |
| HIMSCC.PVM | 33 image regions | MS color editor model labels and component names |
| UMMAP00.PVM | 6 image regions | Map viewer, squad switching and morale |
| UMSTGSEL.PVM | 1 image region | Connection time |
| DIREC00.PVM | 134 image regions | Squad, ship, pilot, mobile suit and weapon displays |
| HIAUTOSAVE.PVM | 8 image regions | Auto-save animation and failure notice |
| HIBTLRESALT.PVM | 14 image regions | Battle losses and unit counters |
| DCNET_PMK.BIN | 175 | Pilot setup, 128 generated name entries, skill commands and confirmation prompts |
| PMAKE00.PVM | 40 image regions | Pilot instructions, stat labels, role labels, ranks and confirmation |
| HISTAGE_SL.PVM | 84 image regions | Faction tabs, save slots, stage progress and file metadata |
| UMTITLE.PVM | 3 image regions | Time limit, target fleets and required supplies |
| NY_MENU00.PVM | 61 image regions | Commands, weapons, unit stats, MS components, disconnect warnings and ship labels |
| DCNET_E03.BIN | 22 | Save and load prompts |
| DCNET_M01.BIN | 23 | Stage names, objectives and title confirmation |
| DCNET_M00.BIN | 256 | Mission objectives, map commands, alerts, ship and weapon labels, and battle prompts |
| DCNET00.BIN | 65 | Skills, ship slots, pilot and CPU labels, rank abbreviations, weapons and empty slot |
| DCNET_E05.BIN | 42 | Advancement and results notices |
| DCNET_K00.BIN | 122 | Ten combat ranks and seven sets of 16 results lines, with 64 embedded line breaks |

The 91-file DCP contains 1,468 executable strings, 792 browser catalog and script entries, 949 texture regions, eight web images, 126 subtitle cues and 60 edits to the credits. The 1,391 game text records in the local preview include the source fingerprint, destination offset, byte limit and calculated advance. Pilot names are provisional romanizations. The active glossary is in work/glossary/game.json. Mission descriptions use a 25-character limit observed on the first Zeon briefing. Other screens need independent renderer checks.

## Playtesting

In 0.1.16 the muted headless Flycast preview displayed both epilogues and the cast roll using temporary attract-mode redirects. See work/ui/0.1.16/screens.json. These captures verify playback through the game decoder. Campaign completion, voice synchronization, the full credit sequence and hardware playback remain unverified. All 17 dialogue movies were also sampled after decoding with FFmpeg. See work/ui/movies/dialogue-en.png and work/ui/movies/check.png.

In 0.1.15 a cold boot with an ordinary Zeon save opened MS Colors and displayed the MS-06F Zaku II F name. The Option menu led to the emblem drawing canvas. The Online Play emblem loader showed its memory card and free block prompts using a 0.1.14 warning state. See work/ui/0.1.15/screens.json. A replay from a 0.1.10-era turn 23 state reached a turn 25 battle, timed out at 600 seconds and showed three enemy MS destroyed, zero allied losses and the end of the report. The new drawing tool captions, scorecard, merit panel and promotion strings need in-game review. The decoded image regions are available under work/ui with the suffix -en.png.

The 0.1.14 cold boot loaded the Zeon squad in Online Play and displayed both auto-save warnings. See work/ui/0.1.14/screens.json. The new editor and equipment strings have passed static checks and need visual verification.

The 0.1.13 cold boot displayed both online save warnings. A second boot stalled during startup. A replay from the earlier 0.1.12 warning state reached the disabled Connect option. See work/ui/0.1.13/screens.json. The phone line confirmation and download list require further testing.

The 0.1.12 headless test loaded a Zeon squad through Online Play, displayed both auto-save warnings and opened the practice description, squad setup, ship selection, pilot list and skill display. It assigned Viper and opened formation setup. See work/ui/0.1.12/screens.json. Practice requires a prepared squad. The emulator did not connect to a network service.

The 0.1.10 test used headless Flycast on a patched copy. The first run created a squad, assigned 12 pilots, verified both confirmation positions and wrote a VMU file. A second cold boot loaded that VMU, opened the first Zeon mission, moved the fleet through 24 turns, displayed the unit list, entered combat and opened Attack and AA Gun. See work/ui/0.1.10/screens.json for the exact frame paths and coordinates.

The Federation campaign, other missions, additional battle outcomes, rank changes, late saves, endings, browser and network behavior remain unverified. The 112 results lines have been checked against the source and for line breaks and byte lengths. Their in-game layout and speaker assignments still need testing.

## Remaining scope

The resource inventory lists 1,749 PVR textures, 93 ordinary images, 20 movies and 674 audio files. The 3,062 referenced and 3,761 unreferenced string candidates include false positives and duplicate substrings. They provide a review queue, with no reliable completion percentage yet. The scanner identifies NUL-terminated CP932 runs, including single-byte kana. Packed text, mixed control sequences and indirect references need further analysis.

- 1ST_READ.BIN includes additional networking, card status and error messages.
- DCNET00.BIN, DCNET_E00 through E04 and DCNET_T00 through T03 need unit, character, skill, tutorial and equipment review.
- DCNET_PMK.BIN includes Japanese keyboard pages and name filters. DCNET_M00.BIN contains additional map data and commands that require inspection.
- Dream Passport retains Japanese character layouts and input dictionaries. Kana character keys still type their original characters. Server content, input dictionaries and unvisited graphics may contain Japanese.
## Campaign movies in 0.1.16

Both faction prologues and epilogues, four Federation briefings, nine Zeon briefings and STAFF.SFD use English video overlays. The staff roll translates the four cast entries, production roles, selected companies and acknowledgments. Japanese staff names and participant handles retain their original spelling. The two opening movies OP and FINALOP2 have no confirmed spoken dialogue in the transcription pass and use their original video. The separate B4 voice clips need further review.

The subtitle timings and credits are in work/translation/en/movies.en.json. The first two columns for dialogue are seconds. Credits use the reference second and top and bottom positions within a scrolling strip. The staff roll advances 56 pixels per second until the Bandai card stops. Source and output hashes and frame counts are in work/ui/movies/verified.json. The 18 rebuilt movies contain 21,436 frames. A byte comparison verified every byte outside the video payloads, including all ADX audio packets.

The dialogue was translated from local Japanese speech recognition with manual corrections based on mission context. A second pass recovered the Side 2 mobile suit trials and the Odessa evacuation. Timing and names are provisional. Cast spellings were checked against [MobyGames](https://www.mobygames.com/game/173982/gundam-battle-online/credits/dreamcast/).

## Build and verification

Run from the project root with Python 3.11, Pillow, NumPy, FFmpeg, ffprobe and Capstone. Install the patch codec with `uv pip install --target work/deps pyxdelta==0.3.0`. The pilot texture renderer uses Windows Arial Narrow Bold.

1. `python tools/disc.py` verifies the input. `python tools/disc.py --extract` writes work/source/disc and files.json.
2. `python -X utf8 tools/build.py` previews all edited text. `python tools/pilot_art.py` writes texture previews.
3. `python -X utf8 tools/build.py --write` builds the DCP, reapplies each xdelta to clean files and compares every byte.
4. `python tools/test_disc.py` creates a private BIN/CUE test copy, verifies original Mode 1 parity, regenerates EDC and ECC for changed sectors and reads the files back.
5. `python tools/inventory.py --write` updates the source inventory and candidate list. `python tools/strip_jp.py` verifies the English exports.

The DCP contains only file-level xdelta patches. All file sizes and disc extents are unchanged. The patch uses the existing Dreamcast memory map and font cache. Real hardware and the Universal Dreamcast Patcher GUI remain untested. Verify that the table at 0x8c101a98 survives all modes and that the affected ASCII renderer fits other UI before wider distribution.

The 0.1.16 patch SHA-256 is 1a7207edf47bc2094d01cb14c6eb1d65f2fd17b5f2336f0ef6ec59c57d3fc929.

## Dream Passport in 0.1.17

The catalog preserves all 797 IDs and the seven empty entries. The builder checks format arguments, font tags and catalog readback. Line breaks follow the English text. Short comment lines at the end keep the original file size. The browser executable uses in-place ASCII replacements within the original zero-terminated strings. Chat join and leave messages retain the escape sequences surrounding nicknames. Clock labels retain their original byte counts.

The disc layout, VQ codebooks, image dimensions, Japanese input mappings and network configuration are unchanged. The eight GIFs have zero padding after the GIF trailer. A hardware test should check browser parsing, text clipping, GIF rendering and the menu transition back to the game. No live network services were used. Localizing these prompts does not restore historical servers.

Run `python tools/check_browser.py <test-directory>` after applying the DCP. The checker compares all eleven browser files to the build inputs and decodes the edited textures under work/ui/0.1.17/decoded.

The 0.1.17 patch SHA-256 is b497f9fe0954ec8a6f70abdb6e77ac38379cf46e455d660b57edcd215af488f6.

The offline route in tools/browser.txt uses a prepared VMU and the local Flycast controller with full-scale trigger input (65535). Home, browser menus, DRICAS and IRC selection, Options and Network Settings are recorded in work/ui/0.1.17/screens.json. No server login was attempted.


## Keyboard and card graphics in 0.1.18

The 50 keyboard regions cover regular, alternate and compact software keyboards. The 48 lobby legend regions span three panels on each of two packed textures. Kana characters remain visible so that they match their output. The entry mode changes retain the original key codes. The six tasks of selecting script, case, character width, conversion, deletion and submission share several labels across layouts.

The download cards use 24 translated names and 12 weapon captions. The original first card provides clean badges for names that overlapped the faction artwork. RGB565 output is limited to the direct-color layout on card 03. The two English-only machine cards remain unchanged. The three STEP bitmaps are Japanese development mockups with placeholder results. The executable scan found no STEP00 or STEP01 reference. The live result UI uses HIBTLRESALT.PVM. IME dictionary entries and sample lobby buffers are outside the confirmed UI. No changes were made to disc extents, executable code, input mappings or the VQ codebooks for this pass.

The 0.1.18 patch SHA-256 is 26e757e5b78501b0843d8bfbccf545435655537dfe7c4af49520a728742e4653.

## Playtest revision 0.1.19

The title now has a dark outline. The overlapping Terms detail was removed from the second network agreement icon. This revision has the same entry counts as 0.1.18. Both builds passed all 91 file checks. Check the local gallery and report under work/playtests/gbo-20261229-0940 for visual coverage.
The 0.1.19 patch SHA-256 is 781269ebe0121ae85c25f6a0abe515fef5850e4c032d794534a3c81a94f3277f.

## Battle replay in 0.1.21

DCP SHA-256 c8e5316740ceeb4e90ba7f95611674c7bef57aeaa70c9b219e3c3abb4c769bc3. The build verifies 1,382 core game entries plus 77 browser executable strings and 792 browser catalog and script entries. Running `python tools/check_browser.py work/emulator/test-0.1.21-k96mz_b8` also decodes the combat texture set, bringing that focused check to 596 regions. The remaining game graphics are included in the overall 949-region count.

Card 03 now names the Heat Axe separately from the Heat Hawk. Battle texture 10 contains five MS part overlays with per-state tinting. Texture 1 contains three connection warnings and texture 22 labels the Zanzibar. The latter two changes were verified by decoding the test disc. Their in-game use remains unconfirmed.

## Suspend and resume in 0.1.22

DCP SHA-256 b087a6bdf02bd1f6bd57a779162cd47dfe3626fc18b42d5d49166219dff6e2a5. The new check covers campaign dialog lines at offsets 0x21314 through 0x21523. The VMU write screen shares the instruction at 0x5489c with the reset screen. These nine in-place records keep the original byte allocations. The focused art checker now includes all 61 NY_MENU00 regions in its 596-region pass. See work/playtests/gbo-20261229-0940/report.md for verified routes.

## Battle text in 0.1.24

The menu width routine at 1ST_READ.BIN + 0x3c0a now uses measured ASCII advances for the 18 and 20 pixel RM04 fonts. The tables occupy replaced comparison code. The alert builder in DCNET_M00.BIN uses the existing glyph record to cache the width, preserving the parser byte count and double-byte handling. The draw loop uses this width for both texture sampling and cursor movement. File sizes, sector locations and font resources are unchanged.

The shared routine also affects other screens using these font modes. The replay covers Zeon Stage 1 in Flycast. Other screens, physical Dreamcast operation and compatibility with in-progress emulator states from earlier builds are unverified. Cold boot with a VMU save for testing.

# Changelog

## 0.8.0 - 2026-12-29
- First public English patch for the Japanese Dreamcast disc T13304M V1.006. Retains the translated files and font fixes tested in 0.1.24.
- Package the full DCP with disc and file verification metadata for Retro Trans Automatic. The developer build produces the underlying file deltas. Release packaging adds the verified metadata to the ZIP comment.

## 0.1.24 - 2026-12-29
- Restored the alert color lookup after calculating each glyph width. Verified the warning, unit list and command panel in a muted headless Zeon Stage 1 replay.
- Added tools/check_battle_font.py for command, scout and alert line widths. See work/playtests/gbo-font-20261229-1029 for the before and after screenshots.

## 0.1.23 - 2026-12-29 (rejected test build)
- Measured the 18 and 20 pixel RM04 glyphs for battle menus and alerts. Menu spacing improved, but the replay exposed invisible alert text. Superseded by 0.1.24.

## 0.1.22 - 2026-12-29
- Shortened suspend and retry messages to fit the 20-character campaign dialog limit. Added a build check for that limit.
- Translated nine shared VMU instructions, covering suspend, resume and interrupted auto-save. Replayed both first missions from isolated VMUs, including a fresh Federation suspend, shutdown and Continue.
- Confirmed all seven recorded fixes on 0.1.22 and verified 91 disc files. The gallery and run report are in work/playtests/gbo-20261229-0940. Tested both Game Over choices after the 250-turn Federation timeout. Neither campaign was cleared.

## 0.1.21 - 2026-12-29
- Translated the five MS component indicators in the battle Info window, including the thruster, and three online battle warnings. Corrected the Zanzibar label. Added combat art to the disc texture check.
- The transparency in NY_MENU00.PVM texture 10 hid the white labels on light previews. The playtest gallery records the live panel and replay under B04.

## 0.1.20 - 2026-12-29
- Matched Heat Axe on download card 03 to the original weapon label and the in-game equipment table. Made the list of required cards explicit so missing translations stop a build. Separated the Mail Password and Go to drawing rectangles.

## 0.1.19 - 2026-12-29
- Added a black outline to the English title caption after a cold boot showed low contrast against the ship. Separated the overlapping Terms icon and Manual Terms label.
- Reapplied all 91 deltas, checked disc readback and decoded 535 browser, lobby and title regions. Confirmed the title, Latin and kana controls from a cold boot in muted Flycast.

## 0.1.18 - 2026-12-29
- Translated 50 Dream Passport and 48 lobby keyboard regions. Kept literal Japanese input characters, function key mappings and the conversion dictionary intact.
- Localized 24 pilot names and 12 weapon captions on 16 downloadable cards, five terms icon regions, the title logo caption and ten combat ranks. Added RGB565 support for one uncompressed card.
- Checked 1,382 game strings and 91 disc files. The keyboard retest passed. The first title retest exposed a contrast issue, addressed in 0.1.19.

## 0.1.17 - 2026-12-29
- Translated all 790 nonempty Dream Passport catalog entries, 77 executable strings and two clock labels. Preserved seven blank slots, formatting codes and chat name markers.
- Updated 343 browser and 52 lobby texture regions plus eight local web images. The changes cover chat, mail, bookmarks, network setup, password fields, player counts and match records.
- Verified all 71 deltas against clean disc files, applied them to a test copy and checked disc readback. Decoded all 395 new texture regions from that copy.
- Verified Home, browser navigation, chat server selection, IRC help, Options and Network Settings in muted headless Flycast. Corrected the local Flycast test controller to use the full 16-bit trigger range. Live services, real hardware and other dialog layouts remain untested.

## 0.1.16 - 2026-12-29
- Added 126 English subtitle cues for both campaign endings, both prologues and all 13 mission briefings. Localized 60 staff roll entries including the cast, role headings, studio names and trial acknowledgments. Preserved staff name spellings and player handles.
- Verified the original frame counts and all bytes outside the MPEG video payloads for 18 SFD files. Reapplied all 43 file deltas and checked disc readback.
- Verified both epilogues and the cast credits through a temporary attract-mode redirect in muted headless Flycast. Added batched Mode 1 sector verification. Real hardware playback and audio synchronization still need testing.

## 0.1.15 - 2026-12-29
- Translated scorecard and pilot merit graphics, promotion ranks through Colonel, the map warning and viewer, emblem tools, MS color labels, connection timer, pilot roster and shared skill labels.
- Added 118 multiplayer menu, matchmaking, chat and emblem messages. The 15 shared skill names use their original table space at DCNET00.BIN 0x4dae4–0x4db8b.
- Verified 1,372 text entries and 403 image regions. Applied all 25 deltas to a clean test image and read back every file. Decoded the 12 newly edited textures from that image.
- Tested MS Colors, the emblem loader and drawing canvas in muted headless Flycast. A separate Zeon battle replay reached the loss counters and end of report.
- Indexed and round-trip checked 797 Dream Passport messages for translation.

## 0.1.14 - 2026-12-29
- Added 23 emblem editor prompts, 24 squad color editor prompts and 34 shared equipment labels.
- Verified 1,184 text entries and 333 texture regions. Reapplied all 19 deltas and verified the patched disc readback.
- Confirmed the main menu and loaded a Zeon squad through both Online Play auto-save warnings on a cold boot in muted headless Flycast. See work/ui/0.1.14/screens.json.

## 0.1.13 - 2026-12-29
- Added 76 lobby records for dial-up charges, login, connection errors, conduct, licenses and downloads.
- Verified 1,103 text entries and 333 texture regions in the 19-file DCP. Reapplied the patch to a clean disc and checked every changed file.
- Reached the Connect description in muted headless Flycast. The loaded squad left Connect disabled. The lobby dialogs still need runtime checks.

## 0.1.12 - 2026-12-29
- Added 63 suspension, resume and online auto-save messages and 134 squad, pilot, mobile suit and weapon texture regions.
- Verified 1,027 text entries and 333 texture regions. Reapplied the 18-file DCP to a clean disc and checked every changed file.
- Tested online-mode entry without connecting, squad setup, pilot assignment, formation, skill and ship displays in muted headless Flycast.

## 0.1.11 - 2026-12-29
- Added 148 formation and practice strings, 69 emblem editor and designer entries, and 17 mobile suit model names. Repacked the skill and model tables within their original extents.
- Translated the auto-save indicator, failure notice and battle losses labels. Verified the 17-file DCP.

## 0.1.10 - 2026-12-28
- Translated the file search and memory-card warning found through a renderer breakpoint.
- Verified 730 text records and 177 texture regions in a 12-file DCP. Reapplied the patch to clean files, regenerated sector parity and read the modified files back.
- Replayed squad creation, VMU save and a fresh load through Zeon stage 1, turn 24 and the first battle commands in muted headless Flycast.
- Corrected battle dialogue fingerprints to cover the exact text bytes without slot padding.

## 0.1.9
- Translated 50 battle menu and stat labels in NY_MENU00.PVM. Verified Attack, Orders, Target, Info and AA Gun.

## 0.1.8
- Added 82 fleet, weapon, map and confirmation strings and 14 faction tab regions. Verified the unit list and pre-battle choice.

## 0.1.7
- Fitted mission objectives to the observed 25-character limit. Translated the three mission condition labels.

## 0.1.6
- Relocated 73 map alerts and updated absolute pointers. Shortened mission titles for the stage banner.

## 0.1.5
- Added 112 battle results lines and translated pilot ranks, file slots and progress labels. Preserved 64 line breaks.

## 0.1.4
- Added save/load dialogs, ranks, result notices and map commands. Fixed a shared sentence ending that appeared under the memory-card prompt.

## 0.1.3
- Built portable headless Flycast. Added scripted input, screenshots and breakpoints. Translated save prompts, stage titles and mission briefings.

## 0.1.2
- Repacked pilot names and skill commands. Translated the first 24 pilot setup texture regions and aligned the Yes/No selection boxes.

## 0.1.1
- Extracted 959 files and checked the five-track source. Added the English preview builder and Mode 1 parity checks.
- Added proportional ASCII spacing and the first startup and pilot prompts. Preserved the independent return stub used by the font loader.

## 0.1.0 - 2026-12-28
- Project initialized from retro-trans/Elminage-II guides: BASE_RULES.md, AGENTS.md, debug_tools_guide.md.
- Fetched game from romsfun (Redump, 7z): Gundam Battle Online (Japan), Dreamcast GD-ROM.
- Disc identity from IP.BIN: GD-ROM1/1, product T13304M, version V1.006, date 20010611, boot 1ST_READ.BIN, title GUNDAM BATTLE ONLINE (LC-T-133).
- Contents: 5-track BIN/CUE set (Track 1 IP/system, Tracks 3 and 5 data, Tracks 2 and 4 audio), 1,188,969,555 bytes total.
- Track 1 hashes recorded: MD5 7fe43b9a30b1bb29002fef68a3bd5e81 / SHA1 6a17626a960764c426497c3a8cb4b793c2809ae2 / CRC32 00eda306.
- Archive kept as work/output/Gundam Battle Online (Japan) (Redump).7z.

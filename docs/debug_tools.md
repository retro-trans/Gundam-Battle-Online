# Dreamcast testing

The headless Flycast fork is in work/emulator/headless at commit ed5094e3c6fe993c468fa64a7cc8a9a58f51fdc3. It uses Direct3D 11 offscreen and the null audio backend. The desktop build used for earlier screenshots has its own profile with aica.Volume set to 0. Its Lua bridge uses per-frame callbacks, so use one request at a time. The headless controller takes a line-based replay and starts a new profile for every run.

| Command | Purpose |
| --- | --- |
| `python tools/headless.py IMAGE.cue tools/boot.txt` | Cold boot, inspect the patched executable, capture screenshots and save slot 1 |
| `python tools/headless.py IMAGE.cue tools/trace_boot.txt` | Break on the shared renderer and inspect registers |
| `python tools/inspect_sh.py 1ST_READ.BIN 4d28 4e40` | Disassemble an offset range and resolve PC-relative constants |
| `python tools/textures.py PMAKE00.PVM` | Decode texture surfaces into work/ui/PMAKE00 |
| `python tools/pilot_art.py` | Preview pilot setup replacements using the original VQ codebooks |
| `python tools/conditions.py` | Preview the stage conditions atlas |
| `python tools/dialogue.py --write` | Audit the results dialogue and preserve the source record IDs |
| `python tools/movie_audit.py --write` | Sample silent frames from each SFD movie |

## 0.1.16 movies

Run `python tools/movies.py` to rebuild edited SFD files in work/source/movies. Add a stem such as EPILOGUE_EF to limit the rebuild. Full builds invoke the same encoder. The cache checks the source, script, encoder code and output hashes. The original 320 by 240 video plays at 30 fps. Captions use Arial Bold and at most two lines. FFmpeg re-encodes MPEG-1 pictures and the inserter distributes them over the original 2,018-byte video payloads. Re-encoding can soften details. The picture boundaries and decoder buffering differ from the retail encoder, so real Dreamcast playback and synchronization need verification.

Run `python tools/movie_replay.py IMAGE.cue EPILOGUE_ZE` for an isolated preview. A disposable track copy redirects the ISO directory extents for OP.SFD and FINALOP2.SFD to the selected movie. The other tracks are read through temporary hard links. This exercises the game decoder through the opening slot. To verify progression into the endings, use the regular patched image and complete each campaign.

## 0.1.15 menus and scorecard

Run tools/colors.txt with the VMU from work/emulator/runs/20261228-172213-894956/profile/data. Frame 12 shows the MS-06F model name. The editor route in tools/editor.txt uses Option on the title screen. The separate tools/emblem.txt route loads slot 4 from the 0.1.14 practice run and shows the emblem file picker.

For the battle result, use tools/timeout.txt with slot 8 from work/emulator/runs/20261228-171756-780921/profile/data. This older save state begins on Zeon turn 23. The turn 25 encounter requires A to proceed. The test ran in segments with save and reload between them. Slot 4 in work/emulator/runs/20261229-084915-729209/profile/data resumes at zero seconds. The result overlay loads from the 0.1.15 disc.

The original HIMSCC.PVM model lettering uses alpha over nearly uniform gold RGB values. Inspect these textures over a dark background. The 0.1.15 previews in work/ui/HIMSCC, UMRESULT, SKDEED, UMMAP00, HISPEDIT and UMSTGSEL were decoded from the patched disc. Their region coordinates are in the corresponding color_art, score_art, merit_art, viewer_art, editor_art and clock_art English JSON files.

## 0.1.12 squad replay

Use tools/squad.txt with the ordinary VMU from the 0.1.10 new game replay. It opens Online Play, confirms both auto-save notices and navigates through the ship and pilot menus. The route stops at pilot details. Use tools/practice.txt to stop at the auto-save warning.

## 0.1.10 replay

Run tools/boot.txt to initialize a blank VMU, then tools/newgame.txt using the resulting T13304M_vmu_save_A1.bin as a seed. For a cold boot from the newly saved squad, run tools/zeon_battle.txt with the VMU from the new game run. The latter route captures 50 frames through turn 24 and the first weapon menu. On the map, X advances the turn. A selects the unit and its action, and the directional pad selects a destination.

The renderer breakpoint at 0x8c014d28 returned r4 = 0x8c063394 and PR = 0x8c01bf7a during the file search. The frame after clearing the breakpoint confirmed the translated search dialog. The corresponding run is 20261228-172210-609478. The new game and battle replays are 20261228-172213-894956 and 20261228-172228-291462.

Slot 5 in the new game profile is the file saved confirmation. Slot 2 in the battle profile is the AA Gun command. The headless controller uses an unsuffixed .state file for slot 0. The local Lua extension supports `trigger L 4` and `trigger R 4` for the analog triggers.

Replace IMAGE.cue with the path printed by tools/test_disc.py. The replay wrapper uses the installed flycast-ai controller. Each run writes session.log, stderr.log, screenshots and a private profile under work/emulator/runs. To replay a save, pass the matching state as `--seed PATH` and issue `load 1` in the route. Use a fresh boot for a changed build. To check VMU persistence, pass the previous run's VMU file via `--seed` and start normally.

## Addresses

| Address | Meaning |
| --- | --- |
| 0x8c010000 | Main executable base |
| 0x8c400000 | Overlay base, shared between screens |
| 0x8c014d28 | Draw string, r4 points to the string, fr4 and fr5 hold coordinates |
| 0x8c0149ae | Draw or cache one character |
| 0x8c014dde | Branch into the proportional ASCII advance |
| 0x8c014df8 | Load the current byte, look up its advance and add it to fr15 |
| 0x8c014e0c | Pointer to the advance table |
| 0x8c014e3c | Independent return stub for the font loader and other callers |
| 0x8c101a98 | 256-byte advance table in a zero-filled region of the executable |
| 0x8c17e432 | Glyph cache keys |
| 0x8c17f404 | Glyph conversion buffer pointer |
| 0x8c17f518 and 0x8c17f51a | Original spacing values |
| 0x8c1863c0 | Font renderer ready flag |
| 0x8c0637c3 | Startup auto-save text |
| 0x8c404584 | Enter squad name prompt when DCNET_PMK.BIN is loaded |

For a renderer breakpoint, compare r4 against the source and destination offsets in work/source/preview.json. Some callers copy strings to the stack. Inspect the string bytes at r4 with read32 in that case. A raised breakpoint switches the emulator to the interpreter. Use clear before resuming the replay. The renderer still draws Japanese double-byte characters at the original 24-unit advance.

The pilot name and skill tables use absolute pointers at offsets 0x68c8 and 0x6ac8. Repacking the strings is confined to 0x3eac–0x4583. Boot messages use fixed stack buffers. The block counts use fullwidth digits and are updated in place. The pilot confirmation uses fullwidth spaces to position both choices over the stock selection boxes.

The headless fork provides input, captures, save states, breakpoints, watchpoints and registers. The game-specific input polling address, thread state, safe halt, scratch memory, hot reload and synthetic scene preview still need investigation. Keep runtime writes out of the font cache, stack, active overlays and VMU buffers.

The lobby overlay DCNET_L00.BIN stores the phone line confirmation at offset 0x24594 and the download labels at 0x25520–0x25cd4. The 0.1.13 replay uses tools/connect.txt with slot 4 from work/emulator/runs/20261229-081149-228541/profile/data. It stops on Connect. The replay loads a 0.1.12 state, so it checks navigation only. Use a cold boot for changed executable data.

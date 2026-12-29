"""Build and verify the English preview against T13304M V1.006."""
import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
import tempfile
import zipfile

from disc import WORK, SOURCE, locate, read, track, tree, verify

from battle_font import alert_metrics, menu_metrics
from browser import BROWSER_FILES, patch_browser

VERSION = "0.1.24"
BOOT = "1ST_READ.BIN"
PILOT = "DCNET_PMK.BIN"
ART = "PMAKE00.PVM"
SAVE_ART = "HISTAGE_SL.PVM"
CONDITIONS = "UMTITLE.PVM"
BATTLE_ART = "NY_MENU00.PVM"
EXTRA_ART = {"HIAUTOSAVE.PVM": "autosave_art", "HIBTLRESALT.PVM": "loss_art",
             "DIREC00.PVM": "squad_art", "UMRESULT.PVM": "score_art",
             "SKDEED.PVM": "merit_art", "UMMAP00.PVM": "viewer_art",
             "HISPEDIT.PVM": "editor_art", "HIMSCC.PVM": "color_art",
             "UMSTGSEL.PVM": "clock_art",
             "LOBBY/NT_MAINPVM.PVM": "nt_mainpvm",
             "LOBBY/NT_FREE2.PVM": "nt_free2",
             "LOBBY/NT_FREE3.PVM": "nt_free3",
             "LOBBY/NT_SETUZOKUMAE.PVM": "nt_setuzokumae",
             "LOBBY/NT_DB.PVM": "nt_stats",
             "LOBBY/NT_RANDOM.PVM": "nt_stats",
             "LOBBY/NT_RANDOM1.PVM": "nt_stats"}
EXTRA_ART.update({"DPTEX/" + key + ".PVR": "dp_" + key.lower()
                  for key in "C_M_S JYOUCYU1 JYOUCYU0 SU_ICO2 TAG_SU OPTION01 OPTION02 OPTION03 VMSPARTS SU_ICON SKB_KANA SKB_EISU SKB_V102".split()})
EXTRA_ART["TITLE00.PVM"] = "logo_art"
EXTRA_ART.update({f"LOBBY/NT_DOWNLOAD{i:02}.PVM": f"card{i:02}"
                  for i in range(1, 19) if i not in (2, 9)})
GROUPS = ((BOOT, "boot"), (PILOT, "pilot"), ("DCNET_E03.BIN", "save"),
          ("DCNET_M01.BIN", "stages"), ("DCNET_M00.BIN", "briefing"),
          ("DCNET00.BIN", "ranks"), ("DCNET_E05.BIN", "results"),
          ("DCNET_M00.BIN", "map"), ("DCNET_K00.BIN", "battle"),
          ("DCNET_K00.BIN", "battle_ranks"),
          ("DCNET_M00.BIN", "alerts"), ("DCNET_M00.BIN", "fleets"),
          ("DCNET_T01.BIN", "formation"), ("DCNET_E00.BIN", "emblems"),
          ("DCNET_E01.BIN", "models"), ("DCNET_L00.BIN", "lobby"))
TABLE = 0xf1a98
TRANSLATIONS = WORK / "translation/en"
DYNAMIC = {0x53a2b: 6, 0x53a6b: 4, 0x53d8f: 28, 0x53dcf: 26,
           0x53e9f: 2, 0x53edf: 0}

def widths():
    table = bytearray([15] * 256)
    for advance, chars in (
        (6, " !.,:;'ilI|"), (8, "tfrj()[]"), (10, "suvxyzck"),
        (11, "aebdghnopq"), (12, "0123456789-+/?"),
        (13, "ABCDEFGHJKLMNOPQRSTUVXYZ"), (15, "mwMW@"),
    ):
        for char in chars:
            table[ord(char)] = min(15, advance + 2)
    return table

def renderer(data):
    # SH-4. Keep the stock character draw, then use the current input byte
    # to index the advance table. The double-byte branch still adds 24.
    if data[TABLE:TABLE+256] != bytes(256):
        raise ValueError("Unexpected width table area")
    data[TABLE:TABLE+256] = widths()
    # The final singleton used to have its own draw path. Send it through
    # the same dispatch as the rest of the string, including the NUL test.
    struct.pack_into("<HH", data, 0x4dde, 0xa00b, 0x60ef)
    struct.pack_into("<11H", data, 0x4df4,
        0xafb1, 0x0009,  # bra 4d5a, nop
        0x03dc, 0x633c,  # mov.b @(r0,r13),r3, extu.b r3,r3
        0xd003, 0x033c,  # load table address, mov.b @(r0,r3),r3
        0x435a, 0xf32d,  # lds r3,fpul, float fpul,fr3
        0xff30, 0xaff0, 0x7e01)  # fadd fr3,fr15, bra 4dea, add #1,r14
    # 4e3c is an independent RTS target used by the font loader.
    struct.pack_into("<I", data, 0x4e0c, 0x8c010000 + TABLE)

def translate(name, group, original):
    data = bytearray(original)
    if name == BOOT:
        renderer(data)
        menu_metrics(data)
    rows = json.loads((TRANSLATIONS / (group + ".en.json")).read_text(encoding="utf8"))
    packed = {}
    tables = {
        "ranks": (0x4dae4, 0x4db8c, range(0x5c484, 0x5c4c0, 4)),
        "formation": (0xc400, 0xc564, range(0x11e88, 0x11f04, 4)),
        "models": (0x810c, 0x8210, range(0xdb1c, 0xdf60, 68)),
    }
    if group in tables:
        start, stop, references = tables[group]
        cursor = start
        data[start:stop] = bytes(stop-start)
        for ref in references:
            pos = struct.unpack_from("<I", original, ref)[0] - 0x8c400000
            encoded = rows[f"{pos:x}"].encode("ascii")
            if not start <= pos < stop or cursor+len(encoded)+1 > stop or pos in packed:
                raise ValueError(f"Invalid {group} table at {pos:x}")
            struct.pack_into("<I", data, ref, 0x8c400000 + cursor)
            packed[pos] = (cursor, len(encoded))
            cursor += len(encoded)+1
    if group == "alerts":
        alert_metrics(data)
        cursor, stop = 0x219a8, 0x224dc
        data[cursor:stop] = bytes(stop-cursor)
        for ref in range(0x47c34, 0x480c0, 16):
            pos = struct.unpack_from("<I", original, ref)[0] - 0x8c400000
            translated = rows[f"{pos:x}"].encode("ascii")
            if cursor+len(translated)+1 > stop or pos in packed:
                raise ValueError(f"Alert table mismatch at {pos:x}")
            struct.pack_into("<I", data, ref, 0x8c400000 + cursor)
            packed[pos] = (cursor,len(translated))
            cursor += len(translated)+1
    if name == PILOT:
        for start, stop, block, limit in ((0x68c8,0x6ac8,0x4420,16), (0x6ac8,0x6b44,0x4584,19)):
            cursor = struct.unpack_from("<I", original, start)[0] - 0x8c400000
            data[cursor:block] = bytes(block-cursor)
            for ref in range(start, stop, 4):
                pos = struct.unpack_from("<I", original, ref)[0] - 0x8c400000
                translated = rows[f"{pos:x}"].encode("ascii")
                if len(translated) > limit or cursor+len(translated)+1 > block:
                    raise ValueError(f"Table overflow at {pos:x}")
                struct.pack_into("<I", data, ref, 0x8c400000 + cursor)
                packed[pos] = (cursor,limit)
                cursor += len(translated)+1
    records = []
    for key, english in rows.items():
        pos = int(key, 16)
        end = original.index(0, pos)
        source = original[pos:end].decode("cp932")
        encoded = english.encode("cp932")
        dest, limit = packed.get(pos, (pos, end-pos))
        if group == "fleets" and 0x21314 <= pos < 0x21524:
            # The campaign dialogs truncate text after 20 visible characters.
            if len(re.sub(r"%c\d", "", english)) > 20:
                raise ValueError(f"Campaign dialog overflow at {key}")
        if group == "battle":
            if pos not in range(0x2100,0x4400,80) or source.count("\n") != english.count("\n"):
                raise ValueError(f"Battle dialogue structure changed at {key}")
            limit = 79
            end = pos + limit
        if pos in DYNAMIC:
            digit = DYNAMIC[pos]
            length = 4 if pos in (0x53a6b, 0x53dcf, 0x53edf) else 2
            if encoded[digit:digit+length] != original[pos+digit:pos+digit+length]:
                raise ValueError(f"{key} block count offset")
        if any(not (' ' <= ch <= '~' or ch in "０　\n") for ch in english):
            raise ValueError(f"{key} unsupported character")
        tokens = r"%(?:[cx]\d|\d*[ds])|\n"
        if re.findall(tokens,source) != re.findall(tokens,english):
            raise ValueError(f"Control markers changed at {key}")
        visible = re.sub(r"%c\d", "", english)
        pixels = max(sum(24 if ch in "０　" else widths()[ord(ch)] for ch in line)
                     for line in visible.split("\n"))
        if len(encoded) > limit or (name in (BOOT, PILOT) and pixels > 450):
            raise ValueError(f"{key} {len(encoded)} bytes, {pixels} units, {english}")
        if pos in packed:
            data[dest:dest+len(encoded)] = encoded
        else:
            data[pos:end] = encoded.ljust(end-pos, b"\0")
        if data[dest:dest+len(encoded)+1] != encoded+b"\0":
            raise ValueError(f"Reinsertion failed at {key}")
        records.append(dict(id=key, file=name, sha256=hashlib.sha256(source.encode("cp932")).hexdigest(),
                            jp=source, en=english, bytes=limit, advance=pixels,
                            destination=hex(dest), dynamic_offset=DYNAMIC.get(pos)))
        print(key, len(encoded), pixels, english)
    return bytes(data), records

def checked_files():
    verify()
    source = {}
    for name, lba, size in tree():
        original = read(lba, size)
        if original != (SOURCE / "disc" / name).read_bytes():
            raise ValueError(f"Extraction mismatch in {name}")
        if name in {f for f, _ in GROUPS} | {ART, SAVE_ART, CONDITIONS, BATTLE_ART} | EXTRA_ART.keys() | set(BROWSER_FILES):
            source[name] = (lba, original)
    return source

def build(write):
    source = checked_files()
    files = {}
    records = []
    for name, group in GROUPS:
        lba, original = source[name]
        modified, rows = translate(name, group, files.get(name, original))
        files[name] = modified
        records.extend(rows)
    for name in BROWSER_FILES:
        files[name] = patch_browser(name, source[name][1])
    if not write:
        return
    from pilot_art import patch as patch_art
    files[ART] = patch_art(source[ART][1])
    files[SAVE_ART] = patch_art(source[SAVE_ART][1], "save_art")
    files[BATTLE_ART] = patch_art(source[BATTLE_ART][1], "battle_art")
    from conditions import patch as patch_conditions
    files[CONDITIONS] = patch_conditions(source[CONDITIONS][1])
    for name, group in EXTRA_ART.items():
        patcher = patch_conditions if group == "loss_art" else patch_art
        files[name] = patcher(source[name][1], group=group)
    from movies import render, scripts
    for key, cues in scripts().items():
        files["STREAM/" + key + ".SFD"] = render(key, cues).read_bytes()
    sys.path.insert(0, str(WORK / "deps"))
    import pyxdelta
    out = WORK / "output"
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        from pathlib import Path
        tmp = Path(temp)
        patch = tmp / f"GBO-English-{VERSION}.dcp"
        with zipfile.ZipFile(patch, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, modified in files.items():
                path = tmp / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(modified)
                delta = tmp / (name + ".xdelta")
                if not pyxdelta.run(str(SOURCE / "disc" / name), str(path), str(delta)):
                    raise ValueError(name)
                archive.write(delta, name + ".xdelta")
        with zipfile.ZipFile(patch) as archive:
            for name, modified in files.items():
                clean = SOURCE / "disc" / name
                delta = archive.extract(name + ".xdelta", tmp / "apply")
                decoded = tmp / "decoded"
                if not pyxdelta.decode(str(clean), delta, str(decoded)) or decoded.read_bytes() != modified:
                    raise ValueError(f"Failed verification for {name}")
        shutil.copyfile(patch, out / patch.name)
    (SOURCE / "preview.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf8")
    print("Verified", len(records), "entries", patch.name)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    build(parser.parse_args().write)

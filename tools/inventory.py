"""Locate candidate C strings and classify all resources. Source text stays local."""
import json
import re
import struct
import hashlib
from collections import Counter
from pathlib import Path
from disc import SOURCE, WORK
from textures import textures

JP = re.compile(r"[ぁ-ヿ一-鿿ｦ-ﾟＡ-Ｚａ-ｚ０-９]")
START = re.compile(rb"[\x20-\x7e\x81-\x9f\xa1-\xdf\xe0-\xfc]{2,}\x00")
TYPES = {
    ".FON":"game font", ".DAT":"browser font", ".SFD":"movie", ".B4":"audio",
    ".PVR":"texture", ".PVM":"texture archive", ".PVP":"palette", ".BMP":"bitmap",
    ".GIF":"bitmap", ".JPG":"bitmap", ".BIN":"executable or overlay",
    ".DPS":"browser script", ".INI":"configuration or browser text",
    ".TXT":"text", ".HTM":"browser page", ".HTML":"browser page",
    ".GMP":"map", ".DRV":"sound driver", ".SMP":"sound sample", ".MLT":"sound bank",
}
def rows(name, data):
    base = 0x8c400000 if data.startswith(b"OVL\0") else 0x8c010000
    pointers = {}
    for i, (value,) in enumerate(struct.iter_unpack("<I", data[:len(data)//4*4])):
        if base <= value < base+len(data):
            pointers.setdefault(value-base, []).append(i*4)
    starts = {m.start() for m in START.finditer(data)} | set(pointers)
    for pos in sorted(starts):
        end = data.find(b"\0", pos, pos+1024)
        if end < 0:
            continue
        raw = data[pos:end]
        try:
            text = raw.decode("cp932")
        except UnicodeDecodeError:
            continue
        if not JP.search(text) or any(ord(ch)<32 and ch not in "\r\n\t" for ch in text):
            continue
        refs = pointers.get(pos,[])
        if not refs and not re.search(r"[ぁ-んァ-ヶ]",text):
            continue
        yield dict(file=name, id=f"{pos:x}", jp=text, width_bytes=len(raw),
                   refs=[hex(i) for i in refs], sha256=hashlib.sha256(raw).hexdigest(),
                   status="candidate" if refs else "unreferenced")

def browser_messages(data):
    seen = set()
    for match in re.finditer(rb'^(\d+)="(.*)"[ \t]*\r?$', data, re.MULTILINE):
        key = match.group(1).decode("ascii")
        if key in seen:
            raise ValueError(f"Duplicate browser message {key}")
        seen.add(key)
        raw = match.group(2)
        source = raw.decode("cp932")
        yield dict(id=key, offset=match.start(2), jp=source, width_bytes=len(raw),
                   sha256=hashlib.sha256(raw).hexdigest(),
                   tokens=re.findall(r"<[^>]+>|%[-+0-9.]*[a-zA-Z%]", source))
    if len(seen) != 797:
        raise ValueError("Unexpected Dream Passport message table")

def inventory(save):
    files = json.loads((SOURCE / "files.json").read_text(encoding="utf8"))
    reviewed = {(r["file"],r["id"]):r for r in json.loads((SOURCE / "preview.json").read_text(encoding="utf8"))}
    candidates = []
    assets = {}
    counts = Counter()
    for name, info in files.items():
        path = SOURCE / "disc" / name
        kind = TYPES.get(path.suffix, "unresolved")
        counts[kind] += 1
        entry = dict(kind=kind, **info)
        assets[name] = entry
        if path.suffix == ".BIN":
            found = list(rows(name,path.read_bytes()))
            seen = {item["id"] for item in found}
            for (file, key), record in reviewed.items():
                if file == name and key not in seen:
                    found.append(dict(record, refs=[], status="inserted"))
            for row in found:
                match = reviewed.get((name,row["id"]))
                if match and row["sha256"] == match["sha256"]:
                    row.update(en=match["en"],status="inserted")
                elif match:
                    raise ValueError(f"Source fingerprint mismatch for {name} {row['id']}")
            candidates.extend(found)
            entry["candidates"] = len(found)
            entry["referenced"] = sum(bool(r["refs"]) for r in found)
            print(name,entry["candidates"],entry["referenced"])
        elif name == "DPETC/MESSAGE.INI":
            messages = list(browser_messages(path.read_bytes()))
            entry["messages"] = len(messages)
            if save:
                (SOURCE / "browser.json").write_text(
                    json.dumps(messages, ensure_ascii=False, indent=2), encoding="utf8")
        elif path.suffix in (".PVM",".PVR"):
            try:
                entry["textures"] = [dict(id=i,name=label,offset=offset,format=fmt,layout=layout,w=w,h=h)
                                     for i,label,offset,fmt,layout,w,h,payload in textures(path.read_bytes())]
            except (ValueError,struct.error):
                entry["review"] = "header unresolved"
    print("Resources", len(assets),dict(counts))
    print("Text",Counter(record["status"] for record in candidates))
    print("Textures", sum(len(f.get("textures",[])) for f in assets.values()))
    if save:
        for name, items in (("inventory",assets), ("candidates",candidates)):
            (SOURCE/(name+".json")).write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding="utf8")

if __name__ == "__main__":
    import sys
    inventory("--write" in sys.argv)

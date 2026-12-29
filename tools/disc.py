"""Read the original GD-ROM by absolute LBA. No writes to the source."""
from pathlib import Path
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
SOURCE = WORK / "source"
TRACKS = (450, 914, 160135, 764, 343251)
SHA1 = (
    "6a17626a960764c426497c3a8cb4b793c2809ae2",
    "9bbbf4ccfc62522b75dbaef65fcd946042f216d3",
    "bd4d4ddb6b26a0c81876ea534a5da8bd7f556257",
    "a11e0cde098df534faf5ab0385a500f03f43e484",
    "e61de6f5805aa050f9204ccbb491928c8e26f961",
)

def track(index):
    return next((WORK / "output").glob(f"*(Track {index}).bin"))

def verify():
    for i, sectors in enumerate(TRACKS, 1):
        with track(i).open("rb") as f:
            if track(i).stat().st_size != sectors * 2352 or hashlib.file_digest(f, "sha1").hexdigest() != SHA1[i-1]:
                raise ValueError(f"Track {i} mismatch")

def locate(lba):
    if 45000 <= lba < 205135:
        return 3, lba - 45000
    if 206124 <= lba < 549150:
        return 5, lba - 205899
    raise ValueError(f"Invalid data LBA {lba}")

def read(lba, size):
    index, sector = locate(lba)
    if size and locate(lba + (size-1)//2048)[0] != index:
        raise ValueError("Cross-track extent")
    with track(index).open("rb") as f:
        f.seek(sector * 2352)
        data = f.read(((size+2047)//2048)*2352)
    return b"".join(data[i+16:i+2064] for i in range(0, len(data), 2352))[:size]

def tree():
    pvd = read(45016, 2048)
    if pvd[:7] != b"\1CD001\1":
        raise ValueError("Bad volume descriptor")
    root = pvd[156:]
    def walk(record, prefix):
        lba, size = struct.unpack_from("<I4xI", record, 2)
        data = read(lba, size)
        pos = 0
        while pos < size:
            length = data[pos]
            if not length:
                pos = (pos//2048+1)*2048
                continue
            entry = data[pos:pos+length]
            pos += length
            name = entry[33:33+entry[32]]
            if name in (b"\0", b"\1"):
                continue
            path = prefix + name.decode("ascii").split(";")[0]
            if entry[25] & 2:
                yield from walk(entry, path + "/")
            else:
                start, length = struct.unpack_from("<I4xI", entry, 2)
                yield path, start, length
    yield from walk(root, "")

if __name__ == "__main__":
    verify()
    files = list(tree())
    print(len(files), "files", sum(f[2] for f in files), "bytes")
    for name, lba, size in files[:12]:
        print(name, lba, size, read(lba, min(size, 16)).hex())
    if "--extract" in sys.argv:
        inventory = {}
        for name, lba, size in files:
            path = SOURCE / "disc" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            data = read(lba, size)
            if len(data) != size:
                raise ValueError(name)
            path.write_bytes(data)
            inventory[name] = dict(lba=lba, size=size, sha256=hashlib.sha256(data).hexdigest())
        (SOURCE / "IP.BIN").write_bytes(read(45000, 32768))
        (SOURCE / "files.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")

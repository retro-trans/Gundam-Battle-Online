"""Apply the preview to a private test copy and regenerate Mode 1 parity."""
import shutil
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

from browser import BROWSER_FILES
from build import ART, SAVE_ART, CONDITIONS, BATTLE_ART, EXTRA_ART, GROUPS, VERSION
from movies import scripts
from disc import WORK, read, track, tree, verify, locate

def tables():
    forward = bytearray(256)
    backward = bytearray(256)
    crc = []
    for i in range(256):
        x = (i << 1) ^ (0x11d if i & 128 else 0)
        forward[i] = x
        backward[x ^ i] = i
        value = i
        for _ in range(8):
            value = (value >> 1) ^ (0xd8018001 if value & 1 else 0)
        crc.append(value)
    return forward, backward, crc

FWD, BACK, CRC = tables()

def parity(data, majors, minors, stride, step):
    out = bytearray(majors*2)
    for major in range(majors):
        index = (major//2)*stride + major%2
        a = b = 0
        for _ in range(minors):
            value = data[index]
            index = (index + step) % (majors*minors)
            a = FWD[a ^ value]
            b ^= value
        a = BACK[FWD[a] ^ b]
        out[major] = a
        out[majors+major] = a ^ b
    return out

def fix(sector):
    crc = 0
    for value in sector[:2064]:
        crc = (crc >> 8) ^ CRC[(crc ^ value) & 255]
    struct.pack_into("<I", sector, 2064, crc)
    sector[2076:2248] = parity(sector[12:2076], 86, 24, 2, 86)
    sector[2248:] = parity(sector[12:2248], 52, 43, 86, 88)

def fix_batch(sectors):
    """Compute Mode 1 parity across a batch of raw GD-ROM sectors."""
    import numpy as np

    crc_table = np.asarray(CRC, dtype="<u4")
    crc = np.zeros(len(sectors), dtype="<u4")
    for column in sectors[:, :2064].T:
        crc = (crc >> 8) ^ crc_table[(crc ^ column) & 255]
    sectors[:, 2064:2068] = crc.view("u1").reshape(-1, 4)
    forward = np.frombuffer(FWD, dtype="u1")
    backward = np.frombuffer(BACK, dtype="u1")
    for majors, minors, stride, step, dest in ((86,24,2,86,2076), (52,43,86,88,2248)):
        major = np.arange(majors)
        start = (major//2)*stride + major%2
        a = np.zeros((len(sectors), majors), dtype="u1")
        b = np.zeros_like(a)
        for minor in range(minors):
            index = 12 + (start + minor*step) % (majors*minors)
            values = sectors[:, index]
            a = forward[a ^ values]
            b ^= values
        a = backward[forward[a] ^ b]
        sectors[:, dest:dest+majors] = a
        sectors[:, dest+majors:dest+2*majors] = a ^ b


def replace_blocks(f, sector, source, data):
    import numpy as np

    for offset in range(0, len(data), 4096*2048):
        block = data[offset:offset+4096*2048]
        if source[offset:offset+len(block)] == block:
            continue
        pos = (sector+offset//2048)*2352
        f.seek(pos)
        raw = bytearray(f.read(((len(block)+2047)//2048)*2352))
        sectors = np.frombuffer(raw, dtype="u1").reshape(-1,2352)
        old = sectors[:,2064:].copy()
        fix_batch(sectors)
        if not np.array_equal(old, sectors[:,2064:]):
            raise ValueError(f"Original sector parity error at {pos}")
        full, tail = divmod(len(block),2048)
        sectors[:full,16:2064] = np.frombuffer(block,dtype="u1",count=full*2048).reshape(-1,2048)
        if tail:
            sectors[-1,16:16+tail] = np.frombuffer(block[-tail:], dtype="u1")
        fix_batch(sectors)
        f.seek(pos)
        f.write(raw)

def apply():
    sys.path.insert(0, str(WORK / "deps"))
    import pyxdelta
    verify()
    original = WORK / "output"
    if not (original / f"GBO-English-{VERSION}.dcp").is_file():
        raise FileNotFoundError(f"Build {VERSION} before applying it")
    output = Path(tempfile.mkdtemp(prefix="test-" + VERSION + "-", dir=WORK / "emulator"))
    cue = next(original.glob("*.cue"))
    shutil.copyfile(cue, output / cue.name)
    for n in range(1, 6):
        path = track(n)
        shutil.copyfile(path, output / path.name)
    entries = {name: (lba, size) for name, lba, size in tree()}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp, zipfile.ZipFile(original / f"GBO-English-{VERSION}.dcp") as patch:
        for name in list(dict.fromkeys(f for f, _ in GROUPS)) + [ART, SAVE_ART, CONDITIONS, BATTLE_ART] + list(EXTRA_ART) + BROWSER_FILES + ["STREAM/"+key+".SFD" for key in scripts()]:
            lba, size = entries[name]
            source = read(lba, size)
            clean = Path(tmp) / name
            clean.parent.mkdir(parents=True, exist_ok=True)
            clean.write_bytes(source)
            delta = patch.extract(name + ".xdelta", tmp)
            target = Path(tmp) / (name + ".new")
            if not pyxdelta.decode(str(clean), delta, str(target)):
                raise ValueError(name)
            data = target.read_bytes()
            if len(data) != size:
                raise ValueError("Unexpected file length")
            index, sector = locate(lba)
            with (output / track(index).name).open("r+b") as f:
                replace_blocks(f, sector, source, data)
                f.seek(sector*2352)
                extracted = b"".join(f.read(2352)[16:2064] for _ in range((size+2047)//2048))[:size]
                if extracted != data:
                    raise ValueError("Patched track readback mismatch")
                print(name, size, "verified")
    print(output / cue.name)

if __name__ == "__main__":
    apply()

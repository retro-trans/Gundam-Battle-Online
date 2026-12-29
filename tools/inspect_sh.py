"""Show SH-4 code and resolved PC-relative constants by file offset."""
import sys
from pathlib import Path
import capstone

def show(data, start, stop, base):
    engine = capstone.Cs(capstone.CS_ARCH_SH, capstone.CS_MODE_SH4)
    engine.skipdata = True
    for ins in engine.disasm(data[start:stop], base + start):
        offset = ins.address - base
        word = int.from_bytes(ins.bytes, "little")
        literal = ""
        if word >> 12 in (9, 13):
            size = 2 if word >> 12 == 9 else 4
            pos = (offset+4)//size*size + size*(word & 255)
            value = int.from_bytes(data[pos:pos+size], "little")
            literal = f" [{pos:x}]={value:x}"
        print(f"{offset:06x} {word:04x} {ins.mnemonic} {ins.op_str}{literal}")

if __name__ == "__main__":
    data = (Path("work/source/disc") / sys.argv[1]).read_bytes()
    base = 0x8c400000 if data[:3] == b"OVL" else 0x8c010000
    show(data, *(int(n, 16) for n in sys.argv[2:4]), base)

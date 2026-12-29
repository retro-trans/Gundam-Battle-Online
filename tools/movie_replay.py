"""Point the attract movie at another SFD in a disposable ISO directory."""
import argparse
import shutil
import struct
import tempfile
from pathlib import Path

from disc import WORK, locate, read, track
from headless import run
from movies import scripts
from test_disc import replace_blocks


def directory(data):
    pos = 0
    while pos < len(data):
        length = data[pos]
        if not length:
            pos = (pos // 2048 + 1)*2048
            continue
        label = data[pos+33:pos+33+data[pos+32]].split(b";")[0]
        yield label, pos
        pos += length


def preview(image, name):
    root = read(45016,2048)[156:]
    main = read(*struct.unpack_from("<I4xI",root,2))
    pos = dict(directory(main))[b"STREAM"]
    lba, size = struct.unpack_from("<I4xI",main,pos+2)
    original = read(lba,size)
    entries = dict(directory(original))
    target = entries[name.encode()+b".SFD"]
    patched = bytearray(original)
    for opening in (b"OP.SFD",b"FINALOP2.SFD"):
        offset = entries[opening]
        patched[offset+2:offset+18] = original[target+2:target+18]
    index, sector = locate(lba)
    with tempfile.TemporaryDirectory(dir=WORK/"emulator") as temp:
        folder = Path(temp)
        shutil.copyfile(image,folder/image.name)
        for i in range(1,6):
            path = image.parent/track(i).name
            if i == index:
                shutil.copyfile(path,folder/path.name)
            else:
                (folder/path.name).hardlink_to(path)
        with (folder/track(index).name).open("r+b") as f:
            f.seek(sector*2352)
            raw = f.read(((size+2047)//2048)*2352)
            current = b"".join(raw[i+16:i+2064] for i in range(0,len(raw),2352))[:size]
            if current != original:
                raise ValueError("Unexpected STREAM directory")
            replace_blocks(f,sector,original,patched)
        steps = [300,240,240,240,240,240,240,240]
        if name == "STAFF":
            steps += [240]*7
        commands = "advance 360\npress A 4\n" + "advance 200\n"*8 + "".join(f"advance {n}\nshot\n" for n in steps)
        run(folder/image.name,commands+"quit\n",[])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image",type=Path)
    parser.add_argument("name",choices=scripts())
    args = parser.parse_args()
    preview(args.image,args.name)

"""Read the English browser assets back from the private GD-ROM test copy."""
import io
import json
from pathlib import Path

from PIL import Image
from browser import BROWSER_FILES, patch_browser
from build import EXTRA_ART, VERSION
from disc import SOURCE, WORK, tree, locate, track
from textures import textures, decode


def check(folder):
    out = WORK / "ui" / VERSION / "decoded"
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    groups = {k:v for k,v in EXTRA_ART.items() if "/" in k or k == "TITLE00.PVM"}
    groups["NY_MENU00.PVM"] = "battle_art"
    remaining = set(BROWSER_FILES) | groups.keys()
    for name, lba, size in tree():
        if name not in remaining:
            continue
        remaining.remove(name)
        index, sector = locate(lba)
        with (folder / track(index).name).open("rb") as f:
            f.seek(sector*2352)
            data = b"".join(f.read(2352)[16:2064] for _ in range((size+2047)//2048))[:size]
        if name in BROWSER_FILES:
            if patch_browser(name, (SOURCE / "disc" / name).read_bytes()) != data:
                raise ValueError(name)
            if name.endswith(".GIF"):
                Image.open(io.BytesIO(data)).save(out / (name.replace("/", "-")+".png"))
            continue
        rows = json.loads((WORK / "translation/en" / (groups[name]+".en.json")).read_text())
        for i, _, _, fmt, layout, w, h, payload in textures(data):
            if str(i) in rows:
                image = decode(fmt, layout, w, h, payload)
                image.save(out / f"{Path(name).stem}-{i}.png")
                count += len(rows.pop(str(i)))
        if rows:
            raise ValueError(name)
    if remaining:
        raise ValueError(remaining)
    print(count, "regions decoded")


if __name__ == "__main__":
    import sys
    check(Path(sys.argv[1]))

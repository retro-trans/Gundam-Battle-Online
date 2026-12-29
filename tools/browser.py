"""Dream Passport message catalog, fixed strings and local web artwork."""
import io
import json
import re
from PIL import Image, ImageDraw, ImageFont
from disc import WORK
from inventory import browser_messages

INI = "DPETC/MESSAGE.INI"
CLOCK = "DPETC/NTP.DPS"
EXE = "2_DP.BIN"
BROWSER_FILES = [INI, CLOCK, EXE, "DPWWW/HELP/MES01.GIF"] + [
    "DPWWW/" + key + ".GIF" for key in ("MES00", "MES01", "C1", "C2", "C3", "C4", "C7")]


def translations(group):
    return json.loads((WORK / "translation/en" / (group+".en.json")).read_text(encoding="utf8"))


def tokens(value):
    return re.findall(r"<(?!br>)[^>]+>|%[-+0-9.]*[a-zA-Z%]|\x1b.|\r?\n", value)


def messages(original):
    rows = translations("browser")
    result = bytearray()
    pos = 0
    expected = {}
    for row in browser_messages(original):
        key, start, source = row["id"], row["offset"], row["jp"]
        value = rows.pop(key) if source else ""
        if (tokens(source) != tokens(value) or '"' in re.sub('<[^>]+>', '', value)
                or (source and not value) or len(value) > 255):
            raise ValueError("Browser message " + key)
        expected[key] = value
        result.extend(original[pos:start])
        result.extend(value.encode("ascii"))
        pos = start + row["width_bytes"]
    result.extend(original[pos:])
    # Keep exact ISO file size using short comment lines like the original catalog.
    gap = len(original) - len(result)
    if rows or gap < 3:
        raise ValueError("Catalog size or key mismatch")
    while gap:
        size = min(gap, 78) if gap > 80 else gap
        result.extend(b"#" + b" "*(size-3) + b"\r\n")
        gap -= size
    if {r["id"]: r["jp"] for r in browser_messages(result)} != expected:
        raise ValueError("Catalog readback")
    return bytes(result)


def graphic(original, lines):
    image = Image.open(io.BytesIO(original)).convert("RGB")
    image.info.clear()
    draw = ImageDraw.Draw(image)
    banner = image.width == 380
    left, right = (28, 368) if banner else (3, 88)
    for y in range(3, image.height-3):
        draw.line((left, y, right, y), image.getpixel((left, y)))
    for n, line in enumerate(lines):
        for size in range(20 if banner else 15, 9, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/ARIALBD.TTF", size)
            if font.getlength(line) <= right-left-4:
                break
        else:
            raise ValueError(line)
        draw.text((left+2, 17+26*n if banner else 10), line, "white", font, anchor="lm")
    buf = io.BytesIO()
    image.quantize(64 if banner else 4).save(buf, format="GIF", optimize=True)
    if buf.tell() > len(original):
        raise ValueError((lines, buf.tell(), len(original)))
    data = buf.getvalue().ljust(len(original), b"\0")
    Image.open(io.BytesIO(data)).load()
    return data


def patch_browser(name, original):
    if name == INI:
        return messages(original)
    if name == EXE:
        data = bytearray(original)
        for key, value in translations("passport").items():
            start = int(key, 16)
            end = original.index(0, start)
            source = original[start:end].decode("cp932")
            if tokens(source) != tokens(value) or len(value) > end-start or original[start-1]:
                raise ValueError(key)
            data[start:end] = value.encode("ascii").ljust(end-start, b"\0")
        return bytes(data)
    web = translations("web")
    if name == CLOCK:
        labels = iter(web["clock"])
        data = re.sub(rb'text="[^"]+"', lambda m: b'text="' + next(labels).encode() + b'"', original)
        if len(data) != len(original) or list(labels):
            raise ValueError(name)
        return data
    return graphic(original, web[name.split("/")[-1][:-4]])

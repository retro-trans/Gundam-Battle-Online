"""Extract Dreamcast PVR textures for an image-text audit."""
from pathlib import Path
import struct
import sys
from PIL import Image
from disc import SOURCE, WORK

def untwiddle(n):
    bits = sum((n >> j & 1) << (2*j) for j in range(10))
    return bits

MORTON = [untwiddle(n) for n in range(1024)]

def pixel(word, fmt):
    if fmt == 0:
        return ((word>>10&31)*255//31, (word>>5&31)*255//31, (word&31)*255//31, (word>>15)*255)
    if fmt == 1:
        return ((word>>11)*255//31, (word>>5&63)*255//63, (word&31)*255//31, 255)
    if fmt == 2:
        return ((word>>8&15)*17, (word>>4&15)*17, (word&15)*17, (word>>12)*17)
    raise ValueError(fmt)

def textures(data):
    start = data.index(b"PVRT")
    for i in range(1000):
        length, fmt, layout, w, h = struct.unpack_from("<IBB2xHH", data, start+4)
        name = data[14+34*i:44+34*i].split(b"\0")[0].decode("ascii","replace") if data[:4] == b"PVMH" else "pvr"
        payload = data[start+16:start+8+length]
        yield i, name, start, fmt, layout, w, h, payload
        start = data.find(b"PVRT",start+8+length)
        if start < 0:
            break

def decode(fmt, layout, w, h, payload):
    if fmt not in (0,1,2) or layout not in (1,3,9,13):
        raise ValueError((fmt,layout))
    image = Image.new("RGBA",(w,h))
    pix = image.load()
    grid = min(w,h)
    if layout == 3:
        code = [pixel(v,fmt) for v in struct.unpack_from("<1024H",payload)]
        for y in range(h//2):
            for x in range(w//2):
                pos = MORTON[y] + 2*MORTON[x]
                j = 4*payload[2048+pos]
                pix[2*x,2*y],pix[2*x,2*y+1],pix[2*x+1,2*y],pix[2*x+1,2*y+1] = code[j:j+4]
    else:
        words = memoryview(payload).cast("H")
        for y in range(h):
            for x in range(w):
                index = y*w+x if layout == 9 else (x//grid+y//grid)*grid*grid+MORTON[y%grid]+2*MORTON[x%grid]
                pix[x,y] = pixel(words[index],fmt)
    return image

if __name__ == "__main__":
    for file in sys.argv[1:]:
        path = SOURCE / "disc" / file
        output = WORK / "ui" / path.stem
        output.mkdir(parents=True, exist_ok=True)
        for i,name,start,fmt,layout,w,h,payload in textures(path.read_bytes()):
            print(i,name,hex(start),fmt,layout,w,h)
            if fmt in (0,1,2) and layout in (1,3,9,13):
                image = decode(fmt,layout,w,h,payload)
                image.save(output / f"{i:03}.png")

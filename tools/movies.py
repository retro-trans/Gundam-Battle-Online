"""Burn localized captions into the original 320x240 Sofdec video sectors."""
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from disc import SOURCE, WORK

SCRIPT = WORK / "translation/en/movies.en.json"
CACHE = SOURCE / "movies"
FFMPEG = ["ffmpeg", "-nostdin", "-loglevel", "error", "-threads", "3"]
FRAME = 320 * 240 * 3
PICTURE = b"\x00\x00\x01\x00"
END = b"\x00\x00\x01\xb7"


def video_offsets(data):
    for start in range(0, len(data), 2048):
        if data[start+12:start+16] != b"\x00\x00\x01\xe0":
            continue
        if data[start+16:start+18] != b"\x07\xee":
            raise ValueError(f"Unexpected video packet at {start}")
        yield start + 30


def fit_stream(video, capacity, count):
    # Keep the original packet cadence. Reserve each coded picture its share
    # of the stream, borrowing from adjacent pictures for larger I frames.
    starts = [m.start() for m in re.finditer(PICTURE, video)]
    if len(starts) != count or len(video)+4 > capacity:
        raise ValueError((count, len(starts), len(video), capacity))
    starts[0] = 0
    for i in range(1, count):
        # Sequence and GOP headers must stay together with the next I picture.
        if video[starts[i]-8:starts[i]-4] == b"\0\0\1\xb8":
            starts[i] = video.rindex(b"\0\0\1\xb3", starts[i-1]+4, starts[i])
    result = bytearray(capacity)
    cursor = 0
    for i, (start, end) in enumerate(zip(starts, starts[1:]+[len(video)])):
        target = i * (capacity-4) // count
        cursor = max(cursor, min(target, capacity-4-(len(video)-start)))
        if abs(cursor-target) > 180000:
            raise ValueError(f"Video buffer drift at frame {i}")
        result[cursor:cursor+end-start] = video[start:end]
        cursor += end-start
    result[-4:] = END
    return result


def caption(text, size, height=None):
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
    lines = text.splitlines()
    if len(lines)>2 or any(font.getlength(line)>294 for line in lines):
        raise ValueError(text)
    image = Image.new("RGB", (320, height or (17*len(lines)+4)))
    draw = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        left, top, right, bottom = font.getbbox(line)
        y = ((height or 21) - bottom - top)//2 + i*17
        draw.text(((320-right-left)//2, y), line, font=font, fill="white")
    return image


def overlays(name, rows, count):
    layers = [[] for _ in range(count)]
    if name == "STAFF":
        # Positions are measured in strips sampled at y=90 every 30 frames.
        for second, top, bottom, text in rows:
            origin = second*56 + 90 + top
            height = bottom-top+2
            label = caption(text, min(13,height-1), height)
            for n in range(max(0, (origin-241)*30//56), count):
                y = origin - round(min(n*56/30, 174*56+39)) - 1
                if y+height <= 0:
                    break
                if y < 240:
                    layers[n].append((label,y))
    else:
        previous = 0
        for start, end, text in rows:
            first, stop = round(start*30), round(end*30)
            if not previous <= first < stop <= count:
                raise ValueError((name, start, end, count))
            previous = stop
            label = caption(text, 15)
            for n in range(first,stop):
                layers[n].append((label, 227-label.height))
    return layers


def encode(source, layers, target):
    decoder = FFMPEG + ["-i", str(source), "-an", "-vf", "setpts=N/(30*TB)", "-fps_mode", "passthrough",
                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    encoder = FFMPEG + ["-f","rawvideo","-s","320x240","-pix_fmt","rgb24",
        "-r","30","-i","-","-an","-c:v","mpeg1video","-threads","3","-g","15",
        "-bf","2","-sc_threshold","1000000000","-q:v","3","-pix_fmt","yuv420p",
        "-f","mpeg1video","-y",str(target)]
    with subprocess.Popen(decoder, stdout=subprocess.PIPE) as dec, \
         subprocess.Popen(encoder, stdin=subprocess.PIPE) as enc:
        for n, items in enumerate(layers):
            frame = dec.stdout.read(FRAME)
            if len(frame) != FRAME:
                raise ValueError(f"Short movie at frame {n}")
            if items:
                image = Image.frombytes("RGB",(320,240),frame)
                for label,y in items:
                    image.paste(label,(0,y))
                frame = image.tobytes()
            enc.stdin.write(frame)
        enc.stdin.close()
        if dec.stdout.read(1) or dec.wait() or enc.wait():
            raise ValueError(source)


def render(name, rows):
    source = SOURCE / "disc/STREAM" / (name+".SFD")
    original = source.read_bytes()
    offsets = list(video_offsets(original))
    payload = b"".join(original[pos:pos+2018] for pos in offsets)
    count = payload.count(PICTURE)
    layers = overlays(name,rows,count)
    key = hashlib.sha256(original + Path(__file__).read_bytes() + json.dumps(rows).encode()).hexdigest()
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / source.name
    stamp = dest.with_suffix(".sha256")
    if dest.exists() and stamp.exists() and stamp.read_text() == key+hashlib.sha256(dest.read_bytes()).hexdigest():
        return dest
    with tempfile.TemporaryDirectory(dir=CACHE) as folder:
        temp = Path(folder)
        video = temp / "sub.m1v"
        encode(source,layers,video)
        stream = fit_stream(video.read_bytes(),len(payload),count)
        data = bytearray(original)
        for i,pos in enumerate(offsets):
            data[pos:pos+2018] = stream[i*2018:(i+1)*2018]
        movie = temp / source.name
        movie.write_bytes(data)
        decoded = subprocess.check_output(["ffprobe","-v","error","-select_streams","v",
            "-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",str(movie)])
        if int(decoded.split(b",")[0].strip()) != count or len(data)!=len(original):
            raise ValueError(name)
        movie.replace(dest)
        stamp.write_text(key+hashlib.sha256(data).hexdigest())
        print(name,count,len(rows),flush=True)
    return dest


def scripts():
    return json.loads(SCRIPT.read_text(encoding="utf8"))


if __name__ == "__main__":
    import sys
    for name, rows in scripts().items():
        if len(sys.argv)==1 or name in sys.argv[1:]:
            render(name,rows)

"""Replace pilot setup labels in the original VQ codebooks and index maps."""
import json
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from textures import textures, decode, MORTON, pixel
from disc import WORK

# Background and lettering colors for the packed menu sprites.
STYLES = {
    "softkey": ("#ffffff00", "#554433"), "lobbykey": ("#b4b4b400","#b4b4b4"),
    "pilotcard": ("#000000", "white"), "weaponcard": ("#080810", "#ffdf94"),
    "red": ("#ff0000", "black"), "blue": ("#2094ff", "black"),
    "dark": ("black", "white"), "orange": ("#c56200", "black"),
    "amber": ("#e68300", "black"), "navy": ("#000029", "white"),
    "gold": ("#00000000", "#e68300"), "gray": ("#00000000", "#aaaaaa"),
    "unit": ("#00001800", "#debd4a"), "model": ("#ddbb4400", "#ddbb44"),
    "dpvmu": ("#bbee88", "black"),
    "dpwhite": ("#00000000", "white"), "dpbutton": ("#ffffee", "#442222"),
    "dpserver": ("#c6b584", "#422110"),
    "clock": ("#ffffff00", "white"),
}

def render(img, x, y, w, h, text, style=None):
    if style == "logo":
        img.paste((0,0,0,0), (x,y,x+w,y+h))
        font = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF", 13)
        if font.getlength(text) > w-4:
            raise ValueError(text)
        ImageDraw.Draw(img).text((x+w//2,y+h//2-1),text,anchor="mm",font=font,
                                 fill="white",stroke_width=1,stroke_fill="black")
        return
    if style in ("zeoncard", "efsfcard"):
        # Long bilingual names previously extended over the faction insignia.
        # Restore the clean badge from the same faction on the first card.
        ref = (WORK / "source/disc/LOBBY/NT_DOWNLOAD01.PVM").read_bytes()
        _, _, _, fmt, layout, tw, th, payload = next(textures(ref))
        template = decode(fmt, layout, tw, th, payload)
        top = 16 if style == "zeoncard" else 80
        img.paste(template.crop((208, top, 256, top+h)), (208, y))
        render(img, x, y, 144, h, text, "pilotcard")
        return
    if style == "passport":
        img.paste((170,153,102,0), (x,y,x+w,y+h))
        for size in range(h-4, 7, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF",size)
            if font.getlength(text) <= w-6:
                break
        else:
            raise ValueError(text)
        ImageDraw.Draw(img).text((x+3,y+h//2-1),text,anchor="lm",font=font,
                                 fill="#ffffbb",stroke_width=2,stroke_fill="#442222")
        return
    if style == "center":
        style = None
        centered = True
    else:
        centered = False
    if style:
        background, ink = STYLES[style]
        img.paste(background, (x,y,x+w,y+h))
    else:
        ink = "white"
        # Reuse the original background gradient for each scanline.
        for row in range(y, y+h):
            samples = [img.getpixel((col,row)) for col in range(x,x+w)]
            shade = min(samples, key=lambda p: sum(p[:3]) if p[3] > 128 else 1000)
            if sum(p[3] < 128 for p in samples) > len(samples)//3:
                shade = (0,0,0,0)
            img.paste(shade,(x,row,x+w,row+1))
    if not text.strip():
        return
    cap = {"softkey": 22, "pilotcard": 25, "weaponcard": 22, "lobbykey": 16}.get(style, h)
    for size in range(min(h, cap), 8, -1):
        face = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF",size)
        left,top,right,bottom = face.getbbox(text)
        if right-left <= w-2 and bottom-top <= h-2:
            break
    else:
        raise ValueError(text)
    offset = (x+(w-right+left)//2-left, y+(h-bottom+top)//2-top)
    if w > 160 and not centered and style not in ("weaponcard", "softkey"):
        offset = (x-left,offset[1])
    ImageDraw.Draw(img).text(offset,text,font=face,fill=ink)

def patch(original, group="pilot_art"):
    rows = json.loads((WORK / "translation/en" / (group+".en.json")).read_text(encoding="utf8"))
    data = bytearray(original)
    for i,name,start,fmt,layout,w,h,payload in textures(original):
        if str(i) not in rows:
            continue
        if layout not in (1,3):
            raise ValueError(name)
        img = decode(fmt,layout,w,h,payload)
        blocks = set()
        for x,y,width,height,text,*style in rows[str(i)]:
            if x < 0 or y < 0 or x+width > w or y+height > h:
                raise ValueError(f"Out of bounds: {name} {text}")
            if x%2 or y%2 or width%2 or height%2:
                raise ValueError("VQ block alignment")
            render(img,x,y,width,height,text,*style)
            blocks.update((col,row) for row in range(y,y+height,2) for col in range(x,x+width,2))
        if layout == 1:
            for x,y in sorted(blocks):
                for col in (x,x+1):
                    for row in (y,y+1):
                        r,g,b,a = img.getpixel((col,row))
                        if fmt == 2:
                            color = (a>>4)<<12 | (r>>4)<<8 | (g>>4)<<4 | (b>>4)
                        elif fmt == 1:
                            color = (r>>3)<<11 | (g>>2)<<5 | (b>>3)
                        elif fmt == 0:
                            color = (a>>7)<<15 | (r>>3)<<10 | (g>>3)<<5 | (b>>3)
                        else:
                            raise ValueError(f"Unsupported pixel format {fmt}")
                        pos = start+16+2*(MORTON[row]+2*MORTON[col])
                        data[pos:pos+2] = color.to_bytes(2,"little")
            if __name__ == "__main__":
                img.save(WORK / "ui" / "NY_MENU00" / f"{i:03}-en.png")
            continue
        codes = [pixel(v,fmt) for v in struct.unpack_from("<1024H",payload)]
        palette = [sum(codes[j:j+4],()) for j in range(0,1024,4)]
        vectors = np.array(palette, dtype=np.int32)
        cache = {}
        for x,y in sorted(blocks):
            target = sum((img.getpixel((x+dx,y+dy)) for dx,dy in [(0,0),(0,1),(1,0),(1,1)]),())
            if target not in cache:
                cache[target] = int(np.argmin(np.sum((vectors - np.array(target, dtype=np.int32))**2, axis=1)))
            pos = start+16+2048+MORTON[y//2]+2*MORTON[x//2]
            data[pos] = cache[target]
        preview = decode(fmt,layout,w,h,data[start+16:start+16+len(payload)])
        print(name,len(blocks),len(cache))
        if __name__ == "__main__":
            folder = {"pilot_art":"PMAKE00","save_art":"HISTAGE_SL","battle_art":"NY_MENU00","autosave_art":"HIAUTOSAVE","squad_art":"DIREC00"}[group]
            preview.save(WORK / "ui" / folder / f"{i:03}-en.png")
    return bytes(data)

if __name__ == "__main__":
    patch((WORK/"source/disc/PMAKE00.PVM").read_bytes())
    patch((WORK/"source/disc/HISTAGE_SL.PVM").read_bytes(),"save_art")
    patch((WORK/"source/disc/NY_MENU00.PVM").read_bytes(),"battle_art")
    patch((WORK/"source/disc/DIREC00.PVM").read_bytes(),"squad_art")

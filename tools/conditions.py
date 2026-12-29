"""Draw mission conditions on the RGB555 stage-title textures."""
import json
from PIL import ImageFont, ImageDraw
from textures import decode, textures, MORTON
from disc import WORK

def patch(original, preview=False, group="conditions_art"):
    data = bytearray(original)
    labels = json.loads((WORK/"translation/en"/(group+".en.json")).read_text())
    for i,name,start,fmt,layout,w,h,payload in textures(original):
        if str(i) not in labels:
            continue
        if (fmt,layout,w,h) != (0,1,256,256):
            raise ValueError(name)
        image = decode(fmt,layout,w,h,payload)
        for x,y,width,height,text in labels[str(i)]:
            shade = image.getpixel((x,y))
            image.paste(shade,(x,y,x+width,y+height))
            size = 22 if group == "conditions_art" else 16
            face = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF",size)
            left,top,right,bottom = face.getbbox(text)
            if right-left > width:
                raise ValueError(text)
            ink = "black" if shade[0]+shade[1]+shade[2] else "white"
            ImageDraw.Draw(image).text((x-left,y+(height-bottom+top)//2-top),text,font=face,fill=ink)
            for col in range(x,x+width):
                for row in range(y,y+height):
                    r,g,b,a = image.getpixel((col,row))
                    color = (a>>7)<<15 | (r>>3)<<10 | (g>>3)<<5 | (b>>3)
                    dest = start+16+2*(MORTON[row]+2*MORTON[col])
                    data[dest:dest+2] = color.to_bytes(2,"little")
        if preview:
            folder = "UMTITLE" if group == "conditions_art" else "HIBTLRESALT"
            image.save(WORK/"ui"/folder/f"{i:03}-en.png")
    return bytes(data)

if __name__ == "__main__":
    patch((WORK/"source/disc/UMTITLE.PVM").read_bytes(), True)

# The icon: a 4 that wears a pilot's cap. 32x32 pixels enlarged twice.
# Usage: icon.py <folder with cap.png of icon_shapes.py> <output.png>. Needs Python 3 with Pillow.
import sys
from PIL import Image, ImageDraw, ImageEnhance
from letters import WIDE
ORANGE, DARK = (242,138,40), (20,20,24)
def small(name, size, n=20):
    im = Image.open(f"{sys.argv[1]}/{name}.png").convert("RGBA"); im = im.crop(im.getbbox()); w, h = size, max(1, round(size*im.height/im.width))
    a = im.getchannel("A").resize((w,h), Image.BOX).point(lambda v: 255 if v > 110 else 0)
    rgb = Image.new("RGBA", im.size, (0,0,0,0)); rgb.paste(im, (0,0), im); c = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.25)).enhance(1.15)
    base = Image.composite(c, Image.new("RGB", im.size, (120,110,95)), im.getchannel("A")).resize((w,h), Image.BOX).quantize(n, kmeans=2).convert("RGB")
    o = base.convert("RGBA"); o.putalpha(a); return o
def paste(ic, im, x, y, edge):
    a = im.getchannel("A")
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)): ic.paste(edge, (x+dx,y+dy), a)
    ic.paste(im, (x,y), im)
def four(ic, x, y, k, color=ORANGE):
    d = ImageDraw.Draw(ic)
    for j,row in enumerate(WIDE["4"].split("|")):
        for i,p in enumerate(row):
            if p == "#": d.rectangle((x+i*k,y+j*k,x+i*k+k-1,y+j*k+k-1), fill=tuple(v*72//100 for v in color) if j == 11 else color)

ic = Image.new("RGB", (32,32), DARK); four(ic, 8, 8, 2); paste(ic, small("cap",20), 7, 1, DARK)
ic.resize((64,64), Image.NEAREST).save(sys.argv[2], optimize=True)

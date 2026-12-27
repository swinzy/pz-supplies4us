# Turns the rendered scene into pixel art and puts the name below it.
# Usage: poster.py <picture of poster_scene.py> <output.png>. Needs Python 3 with Pillow and NumPy.
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import numpy as np
from letters import WIDE, NARROW
N = 256     # pixels of the picture; each becomes 2x2
im = Image.open(sys.argv[1]).convert("RGB"); h = round(N*im.height/im.width)
im = ImageEnhance.Color(im).enhance(1.12).filter(ImageFilter.GaussianBlur(im.width/N*.18)).resize((N,h), Image.BOX)
im = im.filter(ImageFilter.UnsharpMask(1, 90, 0))
# Few colours, with an ordered pattern between them.
bayer = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
a = np.asarray(im).astype(float); t = np.tile(bayer, (h//4+1,N//4+1))[:h,:N]
own = [(44,138,88),(30,96,62),(126,168,96),(92,128,70),(160,30,22),(96,14,12),(236,206,60),(40,72,150),(26,46,100)]   # small things that must keep their colour
found = im.quantize(56, Image.Quantize.MEDIANCUT, kmeans=3).getpalette()[:56*3]
pal = Image.new("P", (1,1)); pal.putpalette((found+[v for c in own for v in c]+found[:3]*256)[:768])
im = Image.fromarray(np.clip(a+t[...,None]*9, 0, 255).astype("u1")).quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
BAND = 64   # taken from the sky
im = im.crop((0, im.height-(N-BAND), N, im.height)); h = im.height
CREAM, ORANGE, DARK = (236,226,200), (242,138,40), (20,20,24)

def put(d, word, x, y, k, color, font, isShaded=True):
    """Letters with k pixels for each of their own, the lowest rows darker."""
    for ch in word:
        rows = font[ch].split("|")
        for j,row in enumerate(rows):
            for i,p in enumerate(row):
                if p == "#": d.rectangle((x+i*k, y+j*k, x+i*k+k-1, y+j*k+k-1), fill=tuple(v*78//100 for v in color) if isShaded and j > 9 else color)
        x += (len(rows[0])+1)*k
    return x-k
def width(word, k, font): return (sum(len(font[c].split("|")[0])+1 for c in word)-1)*k

# SUPPLIES, a larger 4, and US in a block as high as the 4, all on one line.
W, SMALL, LARGE, US = 512, 5, 6, 4
o = Image.new("RGB", (W,W), DARK); o.paste(im.resize((W,h*2), Image.NEAREST), (0,0)); d = ImageDraw.Draw(o)
d.rectangle((0,h*2,W,h*2+3), fill=ORANGE)
pad, gap = 10, 12; block = width("US",US,WIDE)+2*pad; total = width("SUPPLIES",SMALL,NARROW)+width("4",LARGE,WIDE)+block+2*gap
x = (W-total)//2; mid = h*2+2+(W-h*2)//2; top, bottom = mid-6*LARGE, mid+6*LARGE
x = put(d, "SUPPLIES", x, bottom-12*SMALL, SMALL, CREAM, NARROW)+gap
x = put(d, "4", x, top, LARGE, ORANGE, WIDE)+gap
d.rectangle((x,top,x+block-1,bottom-1), fill=ORANGE); d.rectangle((x,bottom-4,x+block-1,bottom-1), fill=tuple(v*70//100 for v in ORANGE)); d.rectangle((x,top,x+block-1,top+1), fill=(255,186,110))
put(d, "US", x+pad, mid-6*US, US, DARK, WIDE, False)
o.save(sys.argv[2], optimize=True)

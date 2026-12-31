"""Labelled sheet of the game's 4-bit sprites: sprites.py OUT.png FIRST LAST [scale] [patched-dir]
Palette (cx,cy) comes from SPOPTION.BIN: rows 0-15 sit at y=240, rows 16-31 at y=496."""
import sys,struct
import numpy as np
sys.path.insert(0,'tools')
import glyphs
from tim import clut_rgb
from PIL import Image,ImageDraw
def pal(V,cx,cy):
    y=(240+cy) if cy<16 else (480+cy);x=(320 if cy<16 else 640)+cx
    return clut_rgb(V[y&511,x:x+16])
def img(V,i,grey=False):
    p=glyphs.pix(V,i)
    if p is None:return None
    r=glyphs.rec(i)
    if grey:return Image.fromarray((p*17).astype(np.uint8)).convert('RGB')
    o=glyphs.O[i*6:i*6+6];c=pal(V,o[2],o[3])[p].copy();c[p==0]=(90,0,90,255);return Image.fromarray(c[...,:3])
def sheet(V,ids,scale,out,grey=False,W=1500):
    items=[];x=y=0;rowh=0
    for i in ids:
        r=glyphs.rec(i);w,h=r[2],r[3]
        if (r[4]>>7&3) or not w:continue
        im=img(V,i,grey);bw=max(w*scale,26)+4
        if x+bw>W:x=0;y+=rowh+14;rowh=0
        items.append((x,y,i,im.resize((w*scale,h*scale),0)));x+=bw;rowh=max(rowh,h*scale)
    S=Image.new('RGB',(W,y+rowh+14),(20,20,20));d=ImageDraw.Draw(S)
    for x,y,i,im in items:d.text((x,y),str(i),fill='yellow');S.paste(im,(x,y+11))
    S.save(out)
if __name__=='__main__':
    s=int(sys.argv[4]) if len(sys.argv)>4 else 3
    sheet(glyphs.vram(),range(int(sys.argv[2]),int(sys.argv[3])+1),s,sys.argv[1],'grey' in sys.argv)

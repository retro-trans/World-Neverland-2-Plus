"""PlayStation TIM decoder used by the game's .TIM/.DAT files (as used by the Dreamcast port).
usage: tim.py FILE OUTDIR   -> decodes every TIM found to PNG"""
import struct,sys,os
import numpy as np
from PIL import Image
def clut_rgb(a):
    a=a.astype(np.uint32);r=(a&31)*255//31;g=(a>>5&31)*255//31;b=(a>>10&31)*255//31
    al=np.where(a==0,0,255)
    return np.stack([r,g,b,al],-1).astype(np.uint8)
def parse(d,o):
    if o+8>len(d) or struct.unpack_from('<I',d,o)[0]!=0x10:return None
    f=struct.unpack_from('<I',d,o+4)[0]
    if f&~0xf or (f&7)>3:return None
    p=o+8;cl=None
    if f&8:
        n,cx,cy,cw,ch=struct.unpack_from('<IHHHH',d,p)
        if n!=12+cw*ch*2 or cw>1024 or ch>512:return None
        cl=(cx,cy,cw,ch,p+12);p+=n
    if p+12>len(d):return None
    n,x,y,w,h=struct.unpack_from('<IHHHH',d,p)
    if n!=12+w*h*2 or w>1024 or h>1024 or p+n>len(d):return None
    return dict(off=o,mode=f&7,clut=cl,x=x,y=y,w=w,h=h,data=p+12,end=p+n)
def image(d,t,ci=0):
    raw=d[t['data']:t['end']];w,h=t['w'],t['h']
    if t['mode']==2:return Image.fromarray(clut_rgb(np.frombuffer(raw,'<u2').reshape(h,w)))
    if t['mode']==1:px=np.frombuffer(raw,np.uint8).reshape(h,w*2)
    else:
        b=np.frombuffer(raw,np.uint8);px=np.stack([b&15,b>>4],-1).reshape(h,w*4)
    if t['clut'] is None:return Image.fromarray((px*(17 if t['mode']==0 else 1)).astype(np.uint8))
    cx,cy,cw,ch,co=t['clut'];c=np.frombuffer(d,'<u2',cw*ch,co).reshape(ch,cw)
    row=c[ci%ch]; n=16 if t['mode']==0 else 256
    row=np.resize(row,max(n,len(row)))
    return Image.fromarray(clut_rgb(row)[px])
def find(d,step=4):
    o=0
    while o+8<=len(d):
        if d[o]==0x10 and d[o+1:o+4]==b'\0\0\0':
            t=parse(d,o)
            if t: yield t; o=(t['end']+3)&~3; continue
        o+=step
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();os.makedirs(sys.argv[2],exist_ok=True)
    n=os.path.basename(sys.argv[1])
    for i,t in enumerate(find(d)):
        print(i,'%x'%t['off'],t['mode'],t['x'],t['y'],t['w'],t['h'],t['clut'])
        image(d,t).save('%s/%s_%03d.png'%(sys.argv[2],n,i))

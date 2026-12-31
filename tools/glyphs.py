"""Original glyph sheet from VRAM textures: glyphs.py OUT.png [start end]"""
import sys,struct
import numpy as np
sys.path.insert(0,'tools')
from tim import find
from PIL import Image,ImageDraw
P='work/source/disc/PLUTODC/'
def vram(files=('VRAM23.TIM','VRAM45I.TIM','VRAM0.TIM','VRAM1.TIM')):
    V=np.zeros((512,1024),np.uint16)
    for f in files:
        d=open(P+f,'rb').read()
        for t in find(d):
            a=np.frombuffer(d[t['data']:t['end']],'<u2').reshape(t['h'],t['w']);V[t['y']:t['y']+t['h'],t['x']:t['x']+t['w']]=a
            if t['clut']:
                cx,cy,cw,ch,co=t['clut'];V[cy:cy+ch,cx:cx+cw]=np.frombuffer(d,'<u2',cw*ch,co).reshape(ch,cw)
    return V
G=open(P+'GRPDATA.BIN','rb').read();O=open(P+'SPOPTION.BIN','rb').read()
def rec(i):   # sprite i -> x,y,w,h,tpage,u,v,cx,cy
    w=struct.unpack_from('<IHHHHHBBHH',G,i*36);return w[1:]
BASE=2819
def pix(V,i):
    x,y,w,h,tp,u,v,cx,cy=rec(i)
    X=(tp&15)*64;Y=(tp>>4&1)*256;m=tp>>7&3
    if m==0:
        o=np.zeros((h,w),np.uint8)
        for yy in range(h):
            for xx in range(w):
                q=u+xx;o[yy,xx]=V[Y+v+yy,X+q//4]>>(4*(q&3))&15
        return o
    return None
if __name__=='__main__':
    cs=open('work/source/charset.txt',encoding='utf-8').read();V=vram()
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,len(cs))
    sel=[i for i in range(a,b)] if len(sys.argv)>3 else [i for i,c in enumerate(cs) if not('\u4e00'<=c<='\u9fff' or '\u3041'<=c<='\u30fe')]
    n=20;S=Image.new('RGB',(n*40,(len(sel)//n+1)*44),(40,0,60));dr=ImageDraw.Draw(S)
    for k,i in enumerate(sel):
        p=pix(V,BASE+i);im=Image.fromarray((p*17).astype(np.uint8)).resize((p.shape[1]*3,p.shape[0]*3),0)
        x,y=k%n*40,k//n*44;S.paste(im,(x,y+10));dr.text((x,y-1),'%d'%i,fill='yellow')
    S.save(sys.argv[1]);print([(i,cs[i],rec(BASE+i)[2]) for i in sel])

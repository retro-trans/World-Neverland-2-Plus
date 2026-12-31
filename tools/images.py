"""Redraw the image pages (BEG/BOOK/GUIDE/KENPO/TOUR.DAT) in English.
Source: work/translation/en/pages/NAME.txt
  == N                     page number (0 based)
  #box x y w h [nx ny]     keep this rectangle of the original picture (optionally moved)
  #norules                 drop the thin table lines (kept by default)     #rule y x0 x1   add one
  @x y w                   continue at pixel x,y with wrap width w
  text                     one paragraph line; wraps by itself, line pitch 14
  tags: {n}normal {o}orange {p}purple {g}green {b}brown {t}teal {u}blue ; {A}{B}{X}{Y}{L}{R}{START}{>}... icons ;
        {#x,y,w,h} picture taken from this page ; {=x} jump to pixel x ; leading > right-aligned ; leading ^ centred
usage: images.py check | images.py preview NAME FIRST COUNT COLS SCALE OUT.png"""
import sys,os,re,json,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np
import vwf
vwf.FONT.setdefault('&',['.##...','#..#..','#..#..','.##...','#..#.#','#...#.','#..##.','.##..#'])   # not in the game font: & is its control mark
from tim import find
DIR='work/source/disc/PLUTODC/';TX='work/translation/en/pages/'
COL=dict(n=0x318c,o=0x15f,p=0x7c11,g=0x1c8,b=0x15b4,t=0x3980,u=0x5d80,h=0x7de0,e=0x2a81,y=0x13ff);SH=0x5ef7
ICON={'A':(39,180,1,11,11),'B':(42,1,15,11,11),'X':(38,0,29,11,11),'Y':(39,132,43,11,11),'R':(37,1,28,11,11),'L':(43,0,1,11,11),'START':(9,135,0,19,12),
 '>':(27,98,30,8,8),'morning':(5,66,41,12,14),'day':(5,114,41,12,14),'night':(5,162,41,12,14),
 'm1':(67,51,59,35,6),'m2':(16,75,17,35,6),'m3':(22,75,17,35,6),'d1':(17,75,17,35,6),'d4':(67,159,59,35,6),'e1':(108,52,115,35,6),'e3':(5,108,101,35,6)}
_f={}
def dat(n):
    if n not in _f:
        d=open(DIR+n+'.DAT','rb').read();_f[n]=(d,list(find(d)))
    return _f[n]
def pixels(n,i):
    d,T=dat(n);t=T[i];px=np.frombuffer(d[t['data']:t['end']],np.uint8).reshape(t['h'],t['w']*2);cx,cy,cw,ch,co=t['clut']
    import labels
    return labels.patch(n,i,np.frombuffer(d,"<u2",256,co)[px])     # 16-bit colours, 0 = transparent
def parse(n):
    P={};cur=None
    for l in open(TX+n+'.txt',encoding='utf-8').read().split('\n'):
        m=re.match(r'== (\d+)',l)
        if m:cur=P.setdefault(int(m.group(1)),[]);continue
        if cur is not None:cur.append(l)
    for v in P.values():
        while v and not v[-1].strip():v.pop()
    return P
def toks(s):
    out=[]
    for w in re.findall(r'\{[^}]+\}| |[^ {]+',s):out.append(w)
    return out
def icon(n,i,t):
    k=t[1:-1]
    if k in ICON:p,x,y,w,h=ICON[k];return pixels('GUIDE',p)[y:y+h,x:x+w]
    if k[0]=='#':x,y,w,h=map(int,k[1:].split(','));return pixels(n,i)[y:y+h,x:x+w]
def page(n,i,lines,warn=None):
    """plain pages that need a tenth line are set at 12 pixels instead of 14"""
    w=[];r=draw(n,i,lines,w,14)
    if w and not any(l[:1] in('#','@') and l!='#right' for l in lines):w=[];r=draw(n,i,lines,w,12)
    if warn is not None:warn+=w
    return r
def draw(n,i,lines,warn,PITCH):
    src=pixels(n,i);H,W=src.shape;bg=np.bincount((src[:,:100] if '#right' in lines else src).ravel()).argmax();c=np.full((H,W),bg,np.uint16)
    m=src&0x7fff
    if '#norules' not in lines:
        r=(m==0x4f7d)|(m==0x7fff)
        for y in range(H):
            if r[y].sum()>60:c[y][r[y]]=src[y][r[y]]
    def blit(a,x,y):
        h,w=a.shape;a=a[:max(0,H-y),:max(0,W-x)];q=c[y:y+a.shape[0],x:x+a.shape[1]];k=a!=bg;q[k]=a[k]
    X=x=0;y=0;WD=W;col='n'
    for l in lines:
        if l.startswith('#box'):
            v=list(map(int,l.split()[1:]));blit(src[v[1]:v[1]+v[3],v[0]:v[0]+v[2]],*(v[4:6] if len(v)>4 else v[:2]));continue
        if l=='#right':                        # keep the picture down the right side, wrap the text beside it
            e=W-1
            while (src[:,e]!=bg).mean()>.93:e-=1
            c[:,e+1:]=src[:,e+1:];WD=e-3;continue
        if l.startswith('#pic '):              # PAGE x y w h nx ny : clean copy of a picture from another page of this file
            v=list(map(int,l.split()[1:]));blit(pixels(n,v[0])[v[2]:v[2]+v[4],v[1]:v[1]+v[3]],v[5],v[6]);continue
        if l.startswith('#paint '):            # x y w h px py : flood a rectangle with the source colour at px,py
            v=list(map(int,l.split()[1:]));c[v[1]:v[1]+v[3],v[0]:v[0]+v[2]]=src[v[5],v[4]];continue
        if l.startswith('#rule '):
            a,b,e=map(int,l.split()[1:]);c[a,b:e]=0xcf7d;c[a+1,b:e]=0xffff if a+1<H else 0;continue
        if l.startswith('#'):continue
        if l.startswith('@'):
            v=list(map(int,l[1:].split()));X,y=v[0],v[1];WD=v[2] if len(v)>2 else W-X;continue
        al=l[0] if l[:1] in('>','^') and l[1:2]!='}' else '';l=l[1:] if al else l
        # break into lines of items
        rows=[[]];x=0
        def tw(t):
            if t[0]=='{':
                if t[1:-1] in COL:return 0
                a=icon(n,i,t);return a.shape[1]+1 if a is not None else 0
            return sum(vwf.adv(q) for q in t)
        T=toks(l);k=0
        while k<len(T):
            t=T[k]
            if t.startswith('{='):x=int(t[2:-1]);rows[-1].append((x,t));k+=1;continue
            g=[t];k+=1                           # glue: a word plus attached tags/icons
            if t!=' ':
                while k<len(T) and T[k]!=' ' and not T[k].startswith('{='):g.append(T[k]);k+=1
            w=sum(map(tw,g))
            if x+w-1>WD and x>0:
                if t==' ':continue
                rows.append([]);x=0
            if x==0 and t==' ' and len(rows)>1:continue
            for t in g:rows[-1].append((x,t));x+=tw(t)
        for r in rows:
            if y+11>H:warn.append('page %d: too long at "%s"'%(i,''.join(t for _,t in r)[:40]))
            end=max((a+tw(t) for a,t in r if t!=' '),default=0)-1;d=WD-end if al=='>' else (WD-end)//2 if al=='^' else 0
            for a,t in r:
                px=X+a+d
                if t[0]=='{':
                    if t[1:-1] in COL:col=t[1:-1]
                    elif t[1]!='=':
                        b=icon(n,i,t);assert b is not None,(i,t);b=b.copy();o=pixels('GUIDE',0) if t[1:-1] in ICON else src;b[b==np.bincount(o.ravel()).argmax()]=bg
                        if y+1+(12-b.shape[0])//2<H:blit(b,px,max(0,y+1+(12-b.shape[0])//2))
                    continue
                for ch in t:
                    if ch!=' ':
                        for yy,row in enumerate(vwf.cell(ch) if ord(ch)<256 else []):
                            for xx,v in enumerate(row):
                                Y,Q=y+yy,px+xx
                                if v and 0<=Y<H and Q<W:
                                    if v==1:c[Y,Q]=COL[col]|0x8000
                                    elif c[Y,Q]==bg or (c[Y,Q]&0x7fff) in(0x4f7d,0x7fff):c[Y,Q]=SH|0x8000
                    px+=vwf.adv(ch)
            y+=PITCH
    return c,bg
def encode(d,t,c):
    """write the 16-bit picture back as 8-bit pixels plus palette, same size"""
    u=np.unique(c);u=[0]+[int(x) for x in u if x]
    if len(u)>256:raise ValueError('colours %d'%len(u))
    lut={v:k for k,v in enumerate(u)};px=np.vectorize(lut.get,otypes=[np.uint8])(c)
    cx,cy,cw,ch,co=t['clut'];struct.pack_into('<256H',d,co,*(u+[0]*(256-len(u))));d[t['data']:t['end']]=px.tobytes()
def one(a):
    n,i,l=a;w=[]
    try:return n,i,page(n,i,l,w)[0],w
    except Exception as e:return n,i,None,['page %d: %r'%(i,e)]
def render(names):
    import multiprocessing as mp
    J=[(n,i,l) for n in names if os.path.exists(TX+n+'.txt') for i,l in parse(n).items()]
    with mp.Pool(6) as p:return p.map(one,J,chunksize=8)
ALL=('BEG','GUIDE','KENPO','TOUR','BOOK')
def apply(b):
    out={};miss=0
    for n,i,c,w in render(ALL):
        for x in w:b.log.append(n+' '+x)
        d,T=dat(n);q=out.setdefault(n,bytearray(d))
        if c is not None:encode(q,T[i],c)
    for n in ALL:
        t=len(dat(n)[1]);k=len(parse(n)) if os.path.exists(TX+n+'.txt') else 0;b.log.append('image pages %s: %d of %d'%(n,k,t))
    for n,q in out.items():b.files['PLUTODC/%s.DAT'%n]=q
if __name__=='__main__':
    if sys.argv[1]=='check':
        R=render(ALL);print('\n'.join(n+' '+x for n,i,c,w in R for x in w));print(len(R),'pages')
    else:
        from PIL import Image,ImageDraw
        from tim import clut_rgb
        n,a,k,cols,sc,out=sys.argv[2:];a,k,cols=int(a),int(k),int(cols);sc=float(sc);P=parse(n);ii=[i for i in range(a,a+k) if i in P];W,H=int(252*sc),int(126*sc)
        import multiprocessing as mp
        with mp.Pool(6) as p:R=p.map(one,[(n,i,P[i]) for i in ii])
        S=Image.new('RGB',(cols*(W+4),(len(ii)+cols-1)//cols*(H+14)),(40,0,60));dr=ImageDraw.Draw(S)
        for j,(n,i,c,w) in enumerate(R):
            if w:print(w)
            if c is None:continue
            im=Image.fromarray(clut_rgb(c),'RGBA');g=Image.new('RGBA',im.size,(255,247,214,255));g.alpha_composite(im)
            S.paste(g.convert('RGB').resize((W,H),0 if sc==int(sc) else 1),(j%cols*(W+4),j//cols*(H+14)+12));dr.text((j%cols*(W+4),j//cols*(H+14)),'%d'%i,fill='yellow')
        S.save(out)

"""English for text that is part of the game's pictures: interface labels and speech bubbles (sprites listed in
work/translation/en/labels.tsv), title-menu tiles, title picture, calendar and loading screens.
usage: labels.py OUTDIR      writes preview PNGs"""
import os,sys,struct,collections
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import vwf,tagfont,tim as T
DIR='work/source/disc/PLUTODC/';TSV='work/translation/en/labels.tsv'
GL=dict(tagfont.A);GL['!']=(1,['#','#','#','#','.','#']);GL['?']=(1,['##.','..#','.#.','.#.','...','.#.'])
def gadv(ch):return 3 if ch==' ' else max(map(len,GL[ch][1]))+1
def tag(s):
    """tag-font text as a bool array, 8 rows (capitals on rows 1-6)"""
    a=np.zeros((8,sum(map(gadv,s))),bool);x=0
    for ch in s:
        if ch!=' ':
            top,rows=GL[ch]
            for y,r in enumerate(rows):
                for k,c in enumerate(r):
                    if c=='#':a[top+y,x+k]=1
        x+=gadv(ch)
    return a[:,:x-1]
def big(s,sx=1,sy=1):
    """dialogue-font text as a bool array, 12 rows"""
    a=np.zeros((12,vwf.width(s)+2),bool);x=0
    for ch in s:
        if ch!=' ':
            c=np.array([[v==1 for v in r] for r in vwf.cell(ch)]);w=min(12,a.shape[1]-x);a[:,x:x+w]|=c[:,:w]
        x+=vwf.adv(ch)
    k=np.nonzero(a.any(0))[0];a=a[:,k[0]:k[-1]+1]
    return a.repeat(sy,0).repeat(sx,1)
def grow(a,n=1):
    b=np.pad(a,n);o=b.copy()
    for dy in range(-n,n+1):
        for dx in range(-n,n+1):o|=np.roll(np.roll(b,dy,0),dx,1)
    return o
# ---- 4-bit sprites ----
class Vram:
    """nibble access to the texture pages inside the .TIM files"""
    def __init__(s,files):
        s.f=files;s.r=[]
        for n,b in files.items():
            for t in T.find(bytes(b)):s.r.append((n,t))
    def at(s,x,y):                                       # x in nibbles over the whole 1024-word plane
        for n,t in s.r:
            if t['mode']==0 and t['x']*4<=x<(t['x']+t['w'])*4 and t['y']<=y<t['y']+t['h']:
                k=x-t['x']*4;return s.f[n],t['data']+(y-t['y'])*t['w']*2+k//2,k&1
        raise KeyError((x,y))
    def get(s,x,y):b,p,k=s.at(x,y);return b[p]>>(4*k)&15
    def put(s,x,y,v):
        b,p,k=s.at(x,y);b[p]=b[p]&(0x0f if k else 0xf0)|int(v)<<(4*k)
def rows():
    for l in open(TSV,encoding='utf-8'):
        if l.strip() and l[0]!='#':
            a=l.rstrip('\n').split('\t');yield int(a[0]),a[1],a[2]
def sprites(g,files,cs,log):
    V=Vram(files)
    def rec(i):w,h,tp,u,v=struct.unpack_from('<HHHBB',g,i*36+8);return w,h,(tp&15)*256+u,(tp>>4&1)*256+v
    # free space: kanji cells of texture page 23, rows from v=132, which no English text uses
    X0,Y0=7*256,256+132;busy=np.zeros((120,252),bool)
    for i,c in enumerate(cs):
        w,h,x,y=rec(2819+i)
        if X0<=x<X0+252 and y>=Y0 and not '\u4e00'<=c<='\u9fff':busy[y-Y0:y-Y0+12,x-X0:x-X0+12]=1
    def alloc(w,h):
        for y in range(0,120-h):
            free=~busy[y:y+h].any(0);run=0
            for x in range(252):
                run=run+1 if free[x] else 0
                if run==w:busy[y:y+h,x-w+1:x+1]=1;return X0+x-w+1,Y0+y
        raise SystemExit('labels: no texture space left')
    R=[rec(i) for i in range(len(g)//36)]
    def shared(i):                                       # does another sprite cut its picture from the same spot?
        w,h,x,y=R[i];return any((a[0],a[1],a[2],a[3])!=(w,h,x,y) and a[0] and a[2]<x+w and x<a[2]+a[0] and a[3]<y+h and y<a[3]+a[1] for k,a in enumerate(R) if k!=i and struct.unpack_from('<H',g,k*36+12)[0]<128)
    n=0
    for i,kind,text in rows():
        w,h,x,y=rec(i);p=np.array([[V.get(x+a,y+b) for a in range(w)] for b in range(h)],np.uint8);t=tag(text)
        cnt=collections.Counter(p.ravel().tolist())
        if kind in('chip','fit'):
            bg,ink=7,4;top=(h-8)//2;nw=t.shape[1]+4
            if kind=='fit' and nw>max(w,38):log.append('label %d too wide: %s %d>%d'%(i,text,nw,w))
            q=np.full((h,nw),bg,np.uint8);q[top:top+8,2:2+t.shape[1]][t]=ink
        elif kind=='ink':
            ink=max((k for k in cnt if k and k not in(9,13)),key=lambda k:cnt[k]);sh={10:9,14:13}.get(ink) if ink in(10,14) and cnt.get({10:9,14:13}[ink]) else None
            if i in(2126,2127,2128):ink=max((k for k in cnt if k and k!=14),key=lambda k:cnt[k]);sh=None
            nw=max(w,t.shape[1]+2) if i>=3827 or i in(2126,2127,2128,2280,2195,2196,2098,2260,2261,2262) else max(w,t.shape[1]+1);top=(h-8)//2
            q=np.zeros((h,nw),np.uint8);x0=0 if text not in('.','-') else (1 if text=='.' else 2)
            if text=='yr x':
                q=np.zeros((h,nw),np.uint8);x0=11
            if sh:q[top:top+8,x0+1:x0+1+t.shape[1]][t]=sh
            q[top:top+8,x0:x0+t.shape[1]][t]=ink
        elif kind=='bub':
            q=p.copy();fill,ink=(10,11) if i==1747 else (0,1)
            if i!=1747:q[0,2:w-2]=0
            r=q[1:9,2:w-2];r[(r!=5)&(r!=15)&(r!=9)&~((r==6)&(np.arange(8)[:,None]>=6)&((np.arange(w-4)<2)|(np.arange(w-4)>=w-6)))]=fill
            a=(w-t.shape[1])//2;assert a>=2,(i,text,w,t.shape)
            yy=0 if i!=1747 else 1
            for b in range(8):
                for k in range(t.shape[1]):
                    if t[b,k]:q[b+yy,a+k]=ink
        elif kind=='mid':
            q=p.copy()
            if i==2143:q[1:11,1:14]=11;box=(1,10,1,14);fill,ink=11,0
            elif i==2133:q[9:11,5:28]=1;box=(1,10,3,29);fill,ink=1,10
            elif i==2092:box=(1,9,3,45);fill,ink=9,6
            else:box=(1,9,3,45);fill,ink=2,5
            y0,y1,x0,x1=box;r=q[y0:y1,x0:x1]
            r[:]=fill;a=x0+(x1-x0-t.shape[1]+1)//2;yy=y0+(y1-y0-8)//2
            q[yy:yy+8,a:a+t.shape[1]][t]=ink
        elif kind=='slope':                              # rubber stamp that climbs to the right
            q=p.copy()
            r=q[2:13,4:34];r[(r==3)|(r==5)|(r==4)|(r==6)]=np.where(True,7,0)
            q[2,4:19]=p[2,4:19];q[3,2:10]=p[3,2:10];a=5
            for b in range(8):
                for k in range(t.shape[1]):
                    if t[b,k]:q[4+b-round((k-14)/9),a+k]=3
        nw=q.shape[1]
        if nw!=w or shared(i):
            if nw<w and not shared(i):pass
            else:x,y=alloc(nw,h);struct.pack_into('<HBB',g,i*36+12,struct.unpack_from('<H',g,i*36+12)[0]&~0x1f|(x//256)|(16 if y>=256 else 0),x&255,y&255)
            struct.pack_into('<H',g,i*36+8,nw)
        for b in range(h):
            for k in range(nw):V.put(x+k,y+b,q[b,k])
        n+=1
    for i in(2073,2132):                                 # password icon in the pause menu, "Link" title tile
        w,h,x,y=rec(i);p=np.array([[V.get(x+a,y+b) for a in range(w)] for b in range(h)],np.uint8)
        if i==2073:abc(p,9,15,5,(10,15,5))
        else:tile(p,'Link',14,None)
        for b in range(h):
            for k in range(w):V.put(x+k,y+b,p[b,k])
    return n+2
def abc(p,fill,ink,shade,old):
    """p: 24x24 icon; the three kana at its right edge become A B C"""
    r=p[4:21,13:20];r[np.isin(r,old)]=fill
    for k,ch in enumerate('ABC'):
        a=np.array([[c=='#' for c in l] for l in{'A':['.#.','#.#','###','#.#','#.#'],'B':['##.','#.#','##.','#.#','##.'],'C':['.##','#..','#..','#..','.##']}[ch]]);y=4+k*6
        p[y+1:y+6,16:19][a]=shade;p[y:y+5,15:18][a]=ink
# ---- title-menu tiles ----
TILE=['New','Go on','Move','Duel','First','Love']
def tile(p,word,ink,dark,fill=None,inner=1):
    """p: 32x32 index array of one tile, changed in place"""
    r=p[inner:-inner-1,inner:-inner-1]          # 1-pixel frame, last row and column are the shadow gap
    if fill is None:fill=np.bincount(r.ravel()).argmax()
    r[:]=fill
    t=big(word,1,2)
    if t.shape[1]>p.shape[1]-6:t=t[:,:p.shape[1]-6]
    k=np.nonzero(t.any(1))[0];t=t[k[0]:k[-1]+1]
    y=(p.shape[0]-t.shape[0])//2;x=(p.shape[1]-t.shape[1])//2
    o=grow(t)
    if dark is not None:p[y-1:y-1+o.shape[0],x-1:x-1+o.shape[1]][o]=dark
    p[y:y+t.shape[0],x:x+t.shape[1]][t]=ink
def tmenu(b):
    t=next(T.find(bytes(b)));w=t['w']*4;a=np.frombuffer(bytes(b[t['data']:t['end']]),np.uint8);px=np.stack([a&15,a>>4],-1).reshape(t['h'],w)
    for k,word in enumerate(TILE):tile(px[k//2*32:k//2*32+32,k%2*32:k%2*32+32],word,15,None)          # no outline: unselected tiles show the ink dark
    f=px.reshape(-1,2);b[t['data']:t['end']]=(f[:,0]|f[:,1]<<4).astype(np.uint8).tobytes()
# the same tiles inside the manual: page -> [(x,y,word)]
PAGES={('GUIDE',138):[(3,18,'New'),(39,18,'Go on'),(75,18,'Move'),(111,18,'Duel'),(147,18,'Love'),(183,18,'First'),(219,18,'Link')],
 ('GUIDE',139):[(0,4,'New')],('GUIDE',140):[(0,4,'Go on')],('GUIDE',141):[(0,4,'Move')],('GUIDE',142):[(0,4,'Duel')],('GUIDE',143):[(0,4,'Love')],('BEG',4):[(2,15,'Link')]}
def lum(v):v=np.asarray(v,int);return (v&31)*3+(v>>5&31)*6+(v>>10&31)
def patch(n,i,c):
    """c: 16-bit colour array of a manual page, before its pictures are copied"""
    if (n,i)==('GUIDE',58):c=c.copy();abc(c[:24,:24],0x8959,0xffff,0x88d6,(0xffff,0xae3b,0x88d6));return c
    if (n,i)==('BEG',2):c=c.copy();abc(c[98:122,185:209],0x98c7,0x94c6,0x8c63,(0xa54a,0x94c6,0x8c63));return c
    if (n,i)==('GUIDE',105):
        c=c.copy();c[77:87,173:186]=0xc210;t=tag('Cou');c[78:86,173:173+t.shape[1]][t]=0x8842;return c
    if (n,i) not in PAGES:return c
    c=c.copy()
    for x,y,word in PAGES[n,i]:
        r=c[y:y+32,x:x+32];inner=r[2:-3,2:-3].ravel();v,k=np.unique(inner,return_counts=True)
        # fill = the commonest colour that is not white
        L=lum(v);ok=L<lum(0x7fff)*.8;fill=v[ok][k[ok].argmax()];white=v[L.argmax()];dark=v[L.argmin()]
        tile(r,word,white,dark,fill)
    return c
# ---- 16-bit pictures ----
def pic(b):
    t=next(T.find(bytes(b)));a=np.frombuffer(bytes(b[t['data']:t['end']]),'<u2').reshape(t['h'],t['w']);return t,a.copy()
def rgb(a):return np.stack([a&31,a>>5&31,a>>10&31],-1).astype(np.float32)*255/31
def pack(c,old):
    v=np.clip(np.rint(c*31/255),0,31).astype(np.uint16);o=(v[...,0]|v[...,1]<<5|v[...,2]<<10)|(old&0x8000);o[o==0]=0x8000 if (old&0x8000).any() else 1
    return o
def store(b,t,a):b[t['data']:t['end']]=a.astype('<u2').tobytes()
def soft(c,m,x,y,col):
    h,w=m.shape;r=c[y:y+h,x:x+w];r[m]=col
def inpaint(c,m,r=3):
    import cv2
    return cv2.inpaint(np.rint(c).astype(np.uint8),m.astype(np.uint8)*255,r,cv2.INPAINT_TELEA).astype(np.float32)
def loading(b,up=0):
    t,a=pic(b);c=rgb(a);m=np.zeros(a.shape,bool)
    m[118-up:160-up,74:254]=1
    R,G,B=c[...,0],c[...,1],c[...,2]
    base=c.copy()
    # letters are blue with a yellow-green glow; the cloth and the gold emblem are neither
    sel=np.zeros(a.shape,bool);blue=(B>R+40)&(B>90)&(G<170)
    box=np.zeros(a.shape,bool);box[119-up:158-up,75:252]=1
    med=np.stack([np.median(c[100:200,20:60,k]) for k in range(3)])
    glow=(R>150)&(G>190)&(B<190)&(np.abs(c-med).sum(-1)>90)
    sel=box&(blue&(np.abs(c-med).sum(-1)>90)|glow);s=sel.copy()
    for _ in range(2):s=s|np.roll(s,1,0)|np.roll(s,-1,0)|np.roll(s,1,1)|np.roll(s,-1,1)
    c=inpaint(c,s&box,4)
    # small Japanese line under the logo
    k=np.zeros(a.shape,bool);k[222:230,226:310]=1;d=c.copy();c=inpaint(c,k&(np.abs(c-med).sum(-1)>70),3)
    for y,txt,k in((116-up,'Now loading...',2),(142-up,'Please wait a moment.',1)):
        g=big(txt,k,k);x=(320-g.shape[1])//2
        if k==1:g=g|np.pad(g,((0,0),(1,0)))[:,:-1]
        soft(c,grow(g,2),x-2,y-2,(236,255,120));soft(c,grow(g,1),x-1,y-1,(255,255,170));soft(c,g,x,y,(24,40,190))
    store(b,t,pack(c,a))
def title(b):
    t,a=pic(b);c=rgb(a);box=np.zeros(a.shape,bool);box[129:142,70:254]=1
    lumi=c.sum(-1);m=box&(lumi<680)
    for _ in range(2):m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    m[:129]=0;c=inpaint(c,m,4)
    g=big('~ Tales of the Republic of Pluto ~') if '~' in vwf.FONT else big('- Tales of the Republic of Pluto -');x=(322-g.shape[1])//2
    soft(c,grow(g,1),x-1,129,(255,255,255));soft(c,g,x,130,(40,40,48));store(b,t,pack(c,a))
EVENT={1:'Coming of Age/Entrance',2:'New Year/Work Begins',5:'New Year Council',10:'Holiday',15:'Council/Urg Festival',20:'Day of Love',25:'Holiday',28:'Council/Work Ends',29:'Urg Chief Election'}
def calendar(b,log):
    t,a=pic(b);c=rgb(a)
    for d in range(1,31):
        col=0 if d<16 else 1;y=33+12*((d-1)%15);x0,x1=(39,158) if not col else (185,304)
        # the kanji for "day" beside each number
        kx=27 if not col else 173;ex=37 if not col else 183
        side=c[y:y+11,ex:ex+1];c[y:y+11,kx:ex]=side
        if d in EVENT:
            r=c[y:y+11,x0:x1];g=r.sum(-1)>150;m=np.zeros(a.shape,bool);m[y:y+11,x0:x1]=g
            m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1);k=np.zeros_like(m);k[y:y+11,x0:x1]=1;m&=k
            c=inpaint(c,m,3)
            g=big(EVENT[d])
            if g.shape[1]>x1-x0-2:log.append('calendar day %d too wide: %d'%(d,g.shape[1]))
            x=max((x0+x1-g.shape[1])//2,x0+15);q=c[y-1:y+11,x:x+g.shape[1]];q[g[:q.shape[0]]]=(255,255,255)
    store(b,t,pack(c,a))
def apply(b):
    files={n:b.files.get('PLUTODC/'+n) or bytearray(open(DIR+n,'rb').read()) for n in('VRAM23.TIM','VRAM45I.TIM')}
    n=sprites(b.files['PLUTODC/GRPDATA.BIN'],files,b.cs,b.log)
    for k,v in files.items():b.files['PLUTODC/'+k]=v
    for k,f in [('TMENU',tmenu),('E001',title),('E003',lambda x:calendar(x,b.log))]+[('L%02d'%i,(lambda x,u=20 if i==4 else 0:loading(x,u))) for i in range(7)]:
        d=bytearray(open(DIR+k+'.TIM','rb').read());f(d);b.files['PLUTODC/%s.TIM'%k]=d
    b.log.append('labels: %d sprites, 6 title tiles, title picture, calendar, 7 loading screens'%n)
if __name__=='__main__':
    from PIL import Image
    import build,glyphs,sprites as SP
    b=build.Build();b.font();apply(b);print('\n'.join(b.log));out=sys.argv[1]
    g=lambda n:T.image(bytes(b.files['PLUTODC/'+n]),next(T.find(bytes(b.files['PLUTODC/'+n])))).convert('RGB')
    o=Image.new('RGB',(960,960))
    for k,n in enumerate(['E001','E003','L00','L01','L02','L03','L04','L05','L06']):o.paste(g(n+'.TIM'),(k%3*320,k//3*240))
    m=T.image(bytes(b.files['PLUTODC/TMENU.TIM']),next(T.find(bytes(b.files['PLUTODC/TMENU.TIM'])))).convert('L').convert('RGB');o.paste(m.resize((200,240),0),(0,720))
    o.save(out+'/lab_pics.png')
    os.makedirs(out+'/lab',exist_ok=True)
    for n in('VRAM23.TIM','VRAM45I.TIM','VRAM0.TIM','VRAM1.TIM'):open(out+'/lab/'+n,'wb').write(bytes(b.files.get('PLUTODC/'+n) or open(DIR+n,'rb').read()))
    glyphs.P=out+'/lab/';glyphs.G=bytes(b.files['PLUTODC/GRPDATA.BIN']);SP.sheet(glyphs.vram(),[i for i,_,_ in rows()]+[2073,2132],3,out+'/lab_sprites.png',True)

"""Play helper: who is on this map, walk up to somebody and talk.
walk.py SESSION who | talk [NAME] | go X Y | meet DIRECTION | warp MAP TILE_X TILE_Y | maps"""
import sys,os,re,struct,json,tempfile
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import dc
W=0x8c3629c8;REC=0xaf0;SZ=0x1cc;X=0x52;MAP=0x83;NAME=0x191       # world data, first resident, record size, position, given name
class Walk:
    def __init__(s,n):
        s.n=n;import build;b=build.Build();b.font();k,c,t=b.nametable();s.K={}
        for i in range(c):
            o,=struct.unpack_from('<H',k,8*i+6);s.K[k[8*i:8*i+6]]=t[2*o:t.index(b'\0',2*o)].decode('cp932')
        s.cs=b.cs
    def c(s,x):return dc.send(s.n,x)
    def world(s):
        f=os.path.join(tempfile.gettempdir(),'walk_%s.bin'%s.n).replace('\\','/');s.c('dump 0x%x 0xf000 %s'%(W,f));s.d=open(f,'rb').read();s.me=s.d[21];return s.d
    def rec(s,i):return s.d[REC+i*SZ:REC+(i+1)*SZ]
    def pos(s,i):return struct.unpack_from('<2h',s.rec(i),X)
    def name(s,i):
        k=s.rec(i)[NAME:NAME+6];return s.K.get(k) or ''.join(s.cs[c] for c in k if c)
    def step(s,b,f):s.c('press %s %d; adv 2'%(b,f))
    def to(s,x,y,near=0):
        for _ in range(25):
            s.world();px,py=s.pos(s.me);dx,dy=x-px,y-py
            if abs(dx)<=6+near and abs(dy)<=6:return True
            if abs(dy)>6:s.step('DOWN' if dy>0 else 'UP',max(4,min(30,abs(dy)//2*2)))
            else:s.step('RIGHT' if dx>0 else 'LEFT',max(4,min(30,(abs(dx)-near)//2*2)))
        return False
    def here(s):
        s.world();m=s.rec(s.me)[MAP];return [i for i in range(125) if i!=s.me and s.rec(i)[NAME] and s.rec(i)[MAP]==m and s.pos(i)!=(0,0)]
    def boxes(s):
        """message boxes open now (see dbg.py names)"""
        o=s.c('; '.join('r32 0x%x'%(0x8c25e6a4+0x410*k+4) for k in range(16)))
        return sum(1 for x in re.findall(r'ok ([0-9a-f]{8})',o) if 0<int(x,16)&0xffff<0x8000)
    def talk(s,who=None):
        for _ in range(16):
            h=[i for i in s.here() if who is None or s.name(i)==who]
            if not h:return None
            px,py=s.pos(s.me);i=min(h,key=lambda i:abs(s.pos(i)[0]-px)+abs(s.pos(i)[1]-py));x,y=s.pos(i)
            if abs(x-px)<=20 and abs(y-py)<=8 or abs(x-px)<=8 and abs(y-py)<=20:
                b='DOWN' if y>py else 'UP'
                if abs(x-px)>abs(y-py):b='RIGHT' if x>px else 'LEFT'
                s.c('press %s 5; press A 5; adv 40'%b)
                if s.boxes():return s.name(i)
                continue
            if abs(y-py)>8:s.step('DOWN' if y>py else 'UP',max(4,min(30,abs(y-py)//2*2-4)))
            else:s.step('RIGHT' if x>px else 'LEFT',max(4,min(30,(abs(x-px)-14)//2*2)))
        return None
if __name__=='__main__':
    w=Walk(sys.argv[1]);w.world();a=sys.argv[2:]
    if a[0]=='who':
        print('me',w.pos(w.me),'map',w.rec(w.me)[MAP])
        for i in w.here():print(i,w.name(i),w.pos(i))
    if a[0]=='talk':print('talking to',w.talk(a[1] if len(a)>1 else None));print(w.c('shot'))
    if a[0]=='go':print(w.to(int(a[1]),int(a[2])))
    if a[0]=='meet':                       # walk in one direction until somebody answers
        import time;t=time.time()
        while time.time()-t<45:
            if w.here():
                r=w.talk()
                if r:print('talking to',r,w.c('shot'));break
            w.step(a[1],30)
        else:print('nobody',w.pos(w.me),w.c('shot'))
    if a[0]=='maps':
        O=open(os.path.join(HERE,'..','work','source','disc','1ST_READ.BIN'),'rb').read();E=json.load(open(os.path.join(HERE,'..','work','translation','en','strings.json'),encoding='utf-8'))
        for r in json.load(open(os.path.join(HERE,'..','work','source','strings.json'),encoding='utf-8')):
            for k in r['at']:E.setdefault(k,E.get(r['id']))
        for i in range(100):print(i,E.get('%x'%(0x14414c+16*i)) or O[0x14414c+16*i:0x14415c+16*i].split(b'\0')[0].decode('cp932'))
    if a[0]=='warp':                       # the game's own "put this resident on map M at tile X,Y"
        import dbg;g=dbg.Game(sys.argv[1]);m,x,y=map(int,a[1:4])
        g.call(0x8c027138,W+REC+w.me*SZ,m,x,y);g.cmd('adv 90');w.world();print('now on map',w.d[20],w.pos(w.me),g.cmd('shot'))

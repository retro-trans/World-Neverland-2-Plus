"""Movie subtitles: work/translation/en/movies.tsv -> cue tables for tools/subs.s.
usage: subs.py check
       subs.py preview MOVIE OUT.png [COLS]      each cue drawn on its movie frame, with the game font at game position"""
import sys,os,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import vwf
TSV='work/translation/en/movies.tsv';MOVIES=['OPEN01','OPEN02','END01']
TOP=192;ROW0=2;ROWS=36;W=320                             # text strip: picture rows 194-229
LOWY={1:[24],2:[12,24],3:[0,12,24]}                     # the credits fill the middle of the picture
LINEY={1:[12],2:[5,18],3:[0,12,24]}
def load():
    c={m:[] for m in MOVIES}
    for l in open(TSV,encoding='utf-8'):
        if l.strip() and l[0]!='#':
            m,a,b,t=l.rstrip('\n').split('\t');c[m].append((float(a),float(b),t.split('/')))
    return c
def font():
    out=b''
    for i in range(32,127):
        ch=chr(i);rows=[0]*12;adv=3
        if ch==' ':adv=vwf.adv(' ')
        elif ch in vwf.FONT:
            adv=vwf.adv(ch);rows=[sum(1<<(15-x) for x,p in enumerate(r) if p==1) for r in vwf.cell(ch)]
        out+=struct.pack('<H12H6x',adv,*rows)
    return out
def encode(lines,low=False):
    b=b'';ys=LOWY[len(lines)] if low else LINEY[len(lines)]
    for k,l in enumerate(lines):
        w=vwf.width(l);assert w<=W-16,('subtitle too wide',w,l);b+=bytes([(W-w)//2,ys[k]])+l.encode('ascii')+(b'\n' if k<len(lines)-1 else b'\0')
    return b
def tables(base):
    """cue tables and texts for address base -> (bytes, offset 0 = three pointers)"""
    c=load();head=12;tab=b'';txt=b'';ptr=[];pos=head
    size=sum((len(c[m])+1)*8 for m in MOVIES)
    for m in MOVIES:
        ptr.append(base+head+len(tab))
        for a,b,l in c[m]:
            tab+=struct.pack('<HHI',round(a*100),round(b*100),base+head+size+len(txt));txt+=encode(l,m=='END01')
        tab+=struct.pack('<HHI',0xffff,0xffff,0)
    return struct.pack('<3I',*ptr)+tab+txt
def draw(px,lines,low=False):
    """same steps as drawcue + putl; px[y][x] luma of the whole picture"""
    f=font();e=encode(lines,low);m={};i=0
    while True:
        x,y=e[i],e[i+1];i+=2
        while e[i] not in(0,10):
            g=f[(e[i]-32)*32:][:26];i+=1
            for r in range(12):
                bits=struct.unpack_from('<H',g,2+2*r)[0]
                for k in range(16):
                    if bits>>(15-k)&1:
                        for dy in(-1,0,1):
                            for dx in(-1,0,1):m.setdefault((x+k+dx,y+r+dy),16)
                        m[x+k,y+r]=235
            x+=g[0]
        i+=1
        if e[i-1]==0:break
    for (x,y),v in m.items():
        assert 0<=y<ROWS and 0<=x<W,(x,y,lines);px[TOP+ROW0+y][x]=v
def check():
    for m,c in load().items():
        p=0
        for a,b,l in c:
            assert a>=p and b>a and len(l)<=3,(m,a);p=b;n=sum(map(len,l));px=[[0]*W for _ in range(240)];draw(px,l,m=='END01')
            if n/(b-a)>17:print('%s %.1f fast: %.0f characters a second'%(m,a,n/(b-a)))
        print(m,len(c),'cues, last ends',p)
if __name__=='__main__':
    if sys.argv[1]=='check':check()
    else:
        import subprocess;import numpy as np;from PIL import Image
        m=sys.argv[2];c=load()[m];cols=int(sys.argv[4]) if len(sys.argv)>4 else 4;o=Image.new('RGB',(cols*324,(len(c)+cols-1)//cols*244),(70,0,70))
        from concurrent.futures import ThreadPoolExecutor
        def one(k):
            a,b,l=c[k];d=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss','%.2f'%((a+b)/2),'-i','work/source/disc/PLUTODC/%s.SFD'%m,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            i=np.frombuffer(d,np.uint8).reshape(240,320,3).copy();y=np.full((240,320),-1,int).tolist();draw(y,l,m=='END01');y=np.array(y);i[y>=0]=y[y>=0][:,None];return Image.fromarray(i)
        with ThreadPoolExecutor(4) as ex:
            for k,i in enumerate(ex.map(one,range(len(c)))):o.paste(i,(k%cols*324,k//cols*244))
        o.save(sys.argv[3])

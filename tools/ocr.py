"""Read the image pages back into text by matching the game's own 12x12 glyphs.  ocr.py -> work/source/pages/*.json (local only)
Each page: list of rows; row = [[column, char, colour index], ...]; unmatched cells are listed as pictures."""
import sys,os,json,struct;sys.path.insert(0,'tools')
import numpy as np
import glyphs as g
from pages import load
def masks():
    V=g.vram();cs=open('work/source/charset.txt',encoding='utf-8').read();M={}
    for i,c in enumerate(cs):
        p=g.pix(V,2819+i)
        if p is None:continue
        f=np.zeros((12,12),bool);q=p[:12,:12];f[:q.shape[0],:q.shape[1]]=q==10
        if f.any():M.setdefault(f.tobytes(),c)
    return M
def page(d,t):
    px=np.frombuffer(d[t['data']:t['end']],np.uint8).reshape(t['h'],t['w']*2)
    cx,cy,cw,ch,co=t['clut'];pal=np.frombuffer(d,'<u2',256,co)
    return px,pal
SHADOW=0x5ef7;SKIP={0x5ef7,0x4f7d,0x7fff}      # text shadow, table rules
def templates():
    V=g.vram();cs=open('work/source/charset.txt',encoding='utf-8').read();C=[];X=[]
    for i,c in enumerate(cs):
        p=g.pix(V,2819+i)
        if p is None or c in '　':continue
        f=np.zeros((12,12),bool);q=p[:12,:12];f[:q.shape[0],:q.shape[1]]=q==10
        if f.any() and c not in C:C.append(c);X.append(f[0:11].ravel())
    return C,np.array(X)
C,X=templates()
KP='tools/page_kana.json'                    # page-only shapes, labelled by hand: {mask hex: character}
KANA=json.load(open(KP,encoding='utf-8')) if os.path.exists(KP) else {}
UNK={}
def key(m):return np.packbits(m).tobytes().hex()
if KANA:
    C=C+list(KANA.values());X=np.concatenate([X,np.array([np.unpackbits(np.frombuffer(bytes.fromhex(k),np.uint8))[:132].astype(bool) for k in KANA])])
NX=X.sum(1)
def line(px,pal,bg,y,x0,W):
    row=[]
    for k in range((W-x0)//12):
        c=px[y:y+11,x0+12*k:x0+12*k+12]
        if c.shape!=(11,12):continue
        u,n=np.unique(c,return_counts=True);cand=[(int(b),int(a)) for a,b in zip(u,n) if a and a!=bg and int(pal[a])&0x7fff not in SKIP]
        if not cand:continue
        cand.sort(reverse=True);col=cand[0][1];m=(c==col).ravel()
        dist=(X^m).sum(1);b=int(dist.argmin());other=sum(n for n,a in cand[1:])
        if len(cand)<=2 and other<=6 and dist[b]<=2:row.append([x0+12*k,C[b],int(pal[col])&0x7fff,None])
        else:row.append([x0+12*k,None,0,(key(m),C[b],int(dist[b])) if len(cand)==1 else None])
    return row
def read(d,t):
    px,pal=page(d,t);H,W=px.shape;rows=[];pics=[]
    bg=int(np.bincount(px.ravel()).argmax())
    for l in range(9):
        best=None
        for x0 in range(12):                    # some lines are centred, off the 12 px grid
            r=line(px,pal,bg,14*l,x0,W);good=sum(1 for q in r if q[1]);miss=len(r)-good
            if best is None or good-miss>best[0]:best=(good-miss,r)
            if x0==0 and miss==0:break
        r=best[1]
        for q in r:
            if q[1] is None:
                pics.append((l,q[0]))
                if q[3]:UNK.setdefault(q[3][0],[]).append((t['off'],l,q[0],q[3][1],q[3][2]))
        rows.append([q[:3] for q in r])
    return rows,pics
def text(rows):
    out=[]
    for r in rows:
        s='';k=0;col=None
        for x,ch,cl in r:
            c=x//12;s+='\u3000'*(c-k);k=c+1
            s+=ch or '\u25a1'
        out.append(s)
    return out
def job(a):
    n,k=a;d,T=load(n+'.DAT');UNK.clear();R=[];bad=0
    for i in range(k,min(k+40,len(T))):
        r,p=read(d,T[i]);R.append((i,r));bad+=len(p)
    return n,R,bad,dict(UNK)
if __name__=='__main__':
    import multiprocessing as mp,collections
    os.makedirs('work/source/pages',exist_ok=True);F={'BEG':10,'GUIDE':163,'KENPO':59,'TOUR':50,'BOOK':319};A=collections.defaultdict(dict);U=collections.defaultdict(list);bad=0
    with mp.Pool(6) as pool:
        for n,R,b,u in pool.imap_unordered(job,[(n,k) for n,c in F.items() for k in range(0,c,40)]):
            A[n].update(R);bad+=b
            for k,v in u.items():U[k]+=v
    for n in F:
        R=[A[n][i] for i in range(F[n])]
        json.dump(R,open('work/source/pages/%s.json'%n,'w',encoding='utf-8'),ensure_ascii=False)
        open('work/source/pages/%s.txt'%n,'w',encoding='utf-8').write(''.join('== %d\n%s\n'%(i,'\n'.join(text(r)).rstrip()) for i,r in enumerate(R)))
    print(bad,'cells not text',len(U),'unknown shapes covering',sum(map(len,U.values())))
    json.dump(sorted(([k,len(v),v[0][3],v[0][4]] for k,v in U.items()),key=lambda a:-a[1]),open('work/source/pages/unknown.json','w',encoding='utf-8'),ensure_ascii=False)

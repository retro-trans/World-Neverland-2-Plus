"""What is left of an image page once the recognised text is erased.  pageart.py FILE  -> work/source/pages/FILE.pics.json
{page: [[x,y,w,h],...]} : icons and pictures, numbered from 1 in reading order; used by images.py as {1},{2}..."""
import sys,json;sys.path.insert(0,'tools')
import numpy as np
from pages import load
RULES={0x4f7d,0x7fff}
def raw(d,t):
    px=np.frombuffer(d[t['data']:t['end']],np.uint8).reshape(t['h'],t['w']*2).copy()
    cx,cy,cw,ch,co=t['clut'];return px,np.frombuffer(d,'<u2',256,co)
def erased(d,t,rows,extra=()):
    px,pal=raw(d,t);bg=int(np.bincount(px.ravel()).argmax());pic=np.zeros(px.shape,bool)
    for l,r in enumerate(rows):
        for x,ch,cl in r:
            if ch is None:continue
            c=px[14*l:14*l+13,x:x+13];pc=pal[c]&0x7fff
            c[(pc==cl)|(pc==0x5ef7)]=bg
    for x,y,w,h in extra:px[y:y+h,x:x+w]=bg
    return px,pal,bg
def comps(px,pal,bg):
    p=pal[px]&0x7fff;m=(px!=bg)&~np.isin(p,list(RULES))
    H,W=m.shape;lab=np.zeros((H,W),int);out=[]
    g=np.pad(m,2);dil=np.zeros_like(m)
    for dy in range(5):
        for dx in range(5):dil|=g[dy:dy+H,dx:dx+W]
    for y in range(H):
        for x in range(W):
            if dil[y,x] and not lab[y,x]:
                st=[(y,x)];lab[y,x]=1;b=[W,H,0,0]
                while st:
                    a,c=st.pop()
                    if m[a,c]:b=[min(b[0],c),min(b[1],a),max(b[2],c+1),max(b[3],a+1)]
                    for e,f in((a+1,c),(a-1,c),(a,c+1),(a,c-1)):
                        if 0<=e<H and 0<=f<W and dil[e,f] and not lab[e,f]:lab[e,f]=1;st.append((e,f))
                if b[2]>b[0]:out.append([b[0],b[1],b[2]-b[0],b[3]-b[1]])
    out.sort(key=lambda b:((b[1]+b[3]//2)//14,b[0]));return out
def job(n):
    d,T=load(n+'.DAT');R=json.load(open('work/source/pages/%s.json'%n,encoding='utf-8'))
    return n,{i:comps(*erased(d,t,R[i])) for i,t in enumerate(T)}
if __name__=='__main__':
    import multiprocessing as mp,collections
    F=sys.argv[1:] or ['BEG','GUIDE','KENPO','TOUR','BOOK']
    with mp.Pool(5) as pool:
        for n,r in pool.imap_unordered(job,F):
            json.dump(r,open('work/source/pages/%s.pics.json'%n,'w'));print(n,'pages with pictures',sum(1 for v in r.values() if v),'of',len(r),[k for k,v in r.items() if v][:60])
    C=collections.Counter()
    for n in F:
        for pg in json.load(open('work/source/pages/%s.json'%n,encoding='utf-8')):
            for r in pg:
                for x,c,cl in r:
                    if c:C[hex(cl)]+=1
    print(C.most_common(20))

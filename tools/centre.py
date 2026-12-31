"""Prompts whose lines were centred by hand for the Japanese text.  The program draws each line at a fixed x, so
English lines of other lengths come out ragged.  find() returns every such line with the x that centres the English.
usage: centre.py        lists the changes"""
import os,sys,re,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import sh4,vwf
from sh4 import u16,u32,lit
DRAW=0x8c014548;MID=160
SKIP={'Kork (swords)','Jima (fists)','Mida (magic)','Rim (sea work)','Baha (forest work)','Gaachi (mine work)','Urg Info, Transfers','Work Tools',
      'Load a password','Enter a password','Move from the Republic of Pluto','Move from the Kingdom of Olrud'}   # menus, flush left
def calls(a=0x8c013000,b=0x8c12e000):
    """(function start, address of 'mov #x,r4', x, y, string address) of every drawstr call with constant arguments"""
    R={};src={};fn=a;x=a
    def step(x):
        w=u16(x);op=w>>12;n=w>>8&15;m=w>>4&15;i=w&255;s=i-256 if i&128 else i
        if op==0xe:R[n]=s;src[n]=x
        elif op==0xd:R[n]=u32(lit(x));src[n]=None
        elif op==7:R[n]=R[n]+s if R.get(n) is not None else None;src[n]=None
        elif op==6 and w&15==3:R[n]=R.get(m);src[n]=None
        elif op==3 and w&15==12:R[n]=R[n]+R[m]&0xffffffff if None not in(R.get(n),R.get(m)) else None;src[n]=None
        elif op in(6,5,9,0,2,3,4,8) and not(op==8 or op==2):
            if op in(6,5,9,3) or op==0 and w&15 in(12,13,14,2,10):R[n]=None;src[n]=None
            if op==4 and w&0xff in(0x00,0x08,0x18,0x28,0x20,0x01,0x09):R[n]=None
    while x<b:
        w=u16(x)
        if w==0x000b:step(x+2);R.clear();x+=4;fn=x;continue
        if w&0xf0ff==0x400b:
            t=R.get(w>>8&15);step(x+2)
            if t==DRAW and None not in(R.get(4),R.get(5),R.get(6)):yield fn,src.get(4),R[4],R[5],R[6]
            for k in range(8):R[k]=None
            x+=4;continue
        step(x);x+=2
def jw(t):return sum(6 if ord(c)<128 or '｡'<=c<='ﾟ' else 12 for c in re.sub(r'&[0-9a]','',t))
def find(occ,en,over):
    """occ: file offset -> Japanese;  yields (address, old x, new x, y, English)"""
    first={}
    for o,t in sorted(occ.items()):first.setdefault(t,'%06x'%o)
    L=[];at={};who={}
    for fn,ad,x,y,p in calls():
        o=p-0x8c010000
        if o not in occ:continue
        e=over.get('%06x'%o,en.get(first[occ[o]]))
        if e is None or '%' in occ[o] or '&a' in e:continue
        L.append((fn,ad,x,y,occ[o],re.sub(r'&[0-9]','',e)));at[ad]=o;who.setdefault(o,set()).add(ad)
    use={}
    for l in L:use.setdefault(l[1],set()).add(l[4])
    near=lambda x,j:abs(x+jw(j)/2-MID);out={}
    ok=lambda l:l[1] is not None and len(use[l[1]])==1 and l[5] not in SKIP and l[5][:1] not in ' :-'
    # same x on the next or previous line with another length: a list that is meant to be flush left
    flush=lambda l:any(f==l[0] and b!=l[3] and abs(b-l[3])<=16 and a==l[2] and jw(k)!=jw(l[4]) for f,_,a,b,k,_ in L)
    core=[l for l in L if ok(l) and near(l[2],l[4])<=7 and not flush(l)]
    extra=[l for l in L if l not in core and ok(l) and near(l[2],l[4])<=12 and not flush(l) and any(c[0]==l[0] and 0<abs(c[3]-l[3])<=16 for c in core)]
    for fn,ad,x,y,j,e in core+extra:
        n=round(MID-vwf.width(e)/2);m=max(8,min(127,n))
        out[ad]=(ad,x,m,y,e,j,n-m)
    # x does not fit the instruction: this many pixels go into the text as spaces, if nobody else draws that text
    pad={at[a]:r[6] for a,r in out.items() if r[6]>2 and all(b in out and out[b][6]==r[6] for b in who[at[a]])}
    return sorted(out.values()),pad
if __name__=='__main__':
    import extract
    d='work/translation/en/';r=find(dict(extract.scan()),json.load(open(d+'strings.json',encoding='utf-8')),json.load(open(d+'overrides.json',encoding='utf-8')))
    r,pad=r
    for a,x,n,y,e,j,over in r:print('%x  x %d -> %d%s  y %d  %r'%(a,x,n,'+%d'%over if over>0 else '',y,e))
    print(len(r),'lines,',len(pad),'padded')

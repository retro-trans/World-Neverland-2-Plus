"""Look for text buffers on the stack that longer English could overrun.
For every function that calls sprintf/strcpy/strcat: size of its stack frame against the longest text it can build
(longest format string it refers to, with every %s at its longest argument seen in the function, at least 24 bytes)."""
import sys,os,re,struct
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);os.chdir(os.path.dirname(HERE))
import build,sh4
B=0x8c010000;FN={0x8c0130b0:'sprintf',0x8c013264:'strcpy',0x8c0130ec:'strcat',0x8c10fddc:'macro'}
b=build.Build();b.font();b.strings();EN={o:e for o,n,e in b.occ};O=b.O
def text(p,en):
    o=p-B
    if o in EN and en:return EN[o]
    return O[o:O.index(b'\0',o)]
starts=set(EN)
def strs(v):
    """strings a literal leads to: itself, or a table of pointers"""
    if v-B in starts:return [v]
    if B+0x11e000<=v<B+0x1c8000 and v%4==0:
        out=[]
        for k in range(64):
            p=sh4.u32(v+4*k)
            if p-B in starts:out.append(p)
            else:break
        return out
    return []
funcs=[];cur=B
x=B+0x3000;END=B+0x11e000;start=x
while x<END:
    if sh4.u16(x)==0x000b:funcs.append((start,x+4));start=x+4
    x+=2
rows=[]
for a,z in funcs:
    frame=0;calls=set();S=[];R={}
    for x in range(a,z,2):
        w=sh4.u16(x)
        if w>>8==0x7f and w&128:frame+=256-(w&255)
        l=sh4.lit(x)
        if w>>12==0xd and l<B+len(O)-4:
            v=sh4.u32(l);R[w>>8&15]=v
            if v in FN:calls.add(FN[v])
            else:S+=strs(v)
        elif w>>12==9:
            t=x+4+(w&255)*2;v=struct.unpack_from('<h',O,t-B)[0];R[w>>8&15]=v
        elif w&0xf00f==0x3008 and w>>8&15==15:frame+=R.get(w>>4&15,0) if 0<R.get(w>>4&15,0)<0x4000 else 0
        elif w&0xff0f==0x3f0c:
            v=R.get(w>>4&15,0);v=v-(1<<32) if v>>31 else v
            if v<0:frame-=v
    if not calls-{'macro'} or not S or frame<16:continue
    def worst(en):
        T=[text(p,en) for p in S];args=max([len(t) for t in T if b'%' not in t and len(t)<60]+[24])
        return max(len(t)+t.count(b'%s')*(args-2)+t.count(b'%d')*4 for t in T)
    e,j=worst(1),worst(0);rows.append((frame-e,frame,j,e,a,sorted(calls),len(S)))
rows.sort()
print(len(rows),'functions with a stack frame and text')
for m,f,j,e,a,c,n in rows[:int(sys.argv[1]) if len(sys.argv)>1 else 25]:print('%08x frame %4d  worst Japanese %4d  worst English %4d  spare %4d  %s %d strings'%(a,f,j,e,m,','.join(c),n))

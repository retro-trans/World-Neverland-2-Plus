"""Static analysis of 1ST_READ.BIN: tracks constant registers through straight-line code, records every
string address passed to a call.  Writes work/source/xref.pickle"""
import struct,sys,collections,pickle
sys.path.insert(0,'tools')
from sh4 import D,B,u16,u32,lit
END=0x8c12e000   # code before data area (approx)
def sx8(v):return v-256 if v&128 else v
def run(code_end=END):
    # function starts: every value in a literal pool used by jsr, bsr targets
    calls=collections.defaultdict(list) # target->[(site, regs)]
    heads=set();strrefs=collections.defaultdict(list)
    a=B
    # find literal pools first (so that we skip them)
    pool=set()
    for x in range(B,code_end,2):
        if x in pool:continue
        l=lit(x)
        w=u16(x)
        if l and l+4<B+len(D) and l%4==0: pool|={l,l+2}
        if w>>12==9: pool.add(x+4+(w&255)*2)
    R=[None]*16;x=B;stack={}
    import copy
    labels={}   # forward state at branch targets
    def setlab(t):
        if t>x: labels.setdefault(t,(list(R),dict(stack)))
    pend=None
    while x<code_end:
        if x in pool:x+=2;continue
        if x in labels:
            s=labels.pop(x)
            if dead: R=list(s[0]);stack=dict(s[1])
            else:
                R=[p if p==q else (p if p is not None and q is None else None) if False else (p if p==q else None) for p,q in zip(R,s[0])]
        dead=False
        w=u16(x);n=w>>8&15;m=w>>4&15;op=w>>12;lo=w&15
        site=x;delayed=None
        def ex(w,x):
            n=w>>8&15;m=w>>4&15;op=w>>12;lo=w&15
            l=lit(x)
            if op==0xd: R[n]=u32(l) if l+4<=B+len(D) else None
            elif op==9: 
                v=u16(x+4+(w&255)*2);R[n]=v-65536 if v&0x8000 else v
            elif op==0xe:R[n]=sx8(w&255)
            elif op==7:R[n]=None if not isinstance(R[n],int) else (R[n]+sx8(w&255))&0xffffffff
            elif op==6 and lo==3:R[n]=R[m]
            elif op==6 and lo in(4,5,6):
                if lo==6 and m==15:R[n]=None
                else:
                    R[n]=None
                    if R[m] is not None and m!=n:pass
            elif op==6 and lo==2:
                v=R[m];R[n]=None
                if isinstance(v,int) and B<=v<B+len(D)-4 and v%4==0:R[n]=('mem',v)
            elif op==6:R[n]=None
            elif op==3 and lo==0xc:
                p,q=R[n],R[m]
                R[n]=(p+q)&0xffffffff if isinstance(p,int) and isinstance(q,int) else (('idx',p) if isinstance(p,int) and p>=B else ('idx',q) if isinstance(q,int) and q>=B else None)
            elif op==1 and n==15:stack[lo*4]=R[m]
            elif op==2 and lo==2 and n==15:stack[0]=R[m]
            elif op==5:R[n]=stack.get(lo*4) if m==15 else None
            elif op==8 and n in(4,5):R[0]=None
            elif op==0xc and n in(4,5,6):R[0]=None
            elif op==0xc and n==7:R[0]=(x&~3)+4+(w&255)*4
            elif op==0xc and n in(8,9,10,11) and n>=9:R[0]=None
            elif op==4 and lo in(0,1,4,5,8,9):R[n]=None if lo not in(0,8) or not isinstance(R[n],int) else (R[n]<<{0:1,8:{0:2,1:8,2:16}.get(m,0)}[lo])&0xffffffff
            elif op==0 and lo in(0xc,0xd,0xe):
                b=R[0] if isinstance(R[0],int) and R[0]>=B else R[m];R[n]=('tbl',b) if isinstance(b,int) else None
            elif op==0 and (w&0xff) in(0x29,0x1a,0x0a):R[n]=None
            elif op in(3,2) and lo in(8,9,0xa,0xb,0xe,0xc) and not(op==2 and lo in(8,0xc)):R[n]=None
        if op==0xb or (w&0xf0ff)==0x400b:
            ex(u16(x+2),x+2) if x+2 not in pool else None
            if op==0xb:
                d=w&0xfff;d=d-4096 if d&0x800 else d;t=x+4+d*2
            else:
                t=None
                # register value before the delay slot; recompute
                t=savedR[n] if False else R[n]
            calls[t].append((x,list(R[4:8]),dict(stack)))
            for i in range(8):R[i]=None
            x+=4;continue
        if (w&0xf0ff)==0x402b or op==0xa or w==0x000b:
            if x+2 not in pool:ex(u16(x+2),x+2)
            if op==0xa:
                d=w&0xfff;d=d-4096 if d&0x800 else d;setlab(x+4+d*2)
            if (w&0xf0ff)==0x402b:calls[R[n]].append((x,list(R[4:8]),dict(stack)))
            dead=True;x+=4
            if x not in labels:
                R=[None]*16
                if w!=0xb:pass
            if x not in labels: stack={}
            continue
        if w>>8 in(0x89,0x8b):setlab(x+4+sx8(w&255)*2)
        if w>>8 in(0x8d,0x8f):
            if x+2 not in pool:ex(u16(x+2),x+2)
            setlab(x+4+sx8(w&255)*2);x+=4;continue
        ex(w,x);x+=2
    return calls,pool
dead=False
if __name__=='__main__':
    calls,pool=run()
    pickle.dump((dict(calls),pool),open('work/source/xref.pickle','wb'))
    print(len(calls),'targets',sum(map(len,calls.values())),'calls; unresolved',len(calls.get(None,[])))

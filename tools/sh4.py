"""SH-4 disassembly helpers for 1ST_READ.BIN (load address 0x8c010000).
usage: sh4.py dis ADDR LEN | sh4.py func ADDR | sh4.py refs ADDR"""
import struct,sys,re,functools
import capstone as C
B=0x8c010000
D=open('work/source/disc/1ST_READ.BIN','rb').read()
cs=C.Cs(C.CS_ARCH_SH,C.CS_MODE_SH4)
def u16(a):return struct.unpack_from('<H',D,a-B)[0]
def u32(a):return struct.unpack_from('<I',D,a-B)[0]
def lit(a):
    w=u16(a)
    if w>>12==0xd:return ((a+4)&~3)+(w&255)*4
    return None
def text(a):
    l=lit(a);w=u16(a)
    for i in cs.disasm(D[a-B:a-B+2],a):
        s=i.mnemonic+' '+i.op_str
        if l is not None and l-B+4<=len(D):
            v=u32(l);s='mov.l r%d <- [%x]=%08x'%(w>>8&15,l,v)
            if B<=v<B+len(D):
                b=D[v-B:v-B+48].split(b'\0')[0]
                try:
                    t=b.decode('cp932')
                    if len(t)>1 and all(ord(c)>31 for c in t):s+='  "'+t+'"'
                except UnicodeDecodeError:pass
        elif w>>12==9:
            m=a+4+(w&255)*2;s='mov.w r%d <- [%x]=%x'%(w>>8&15,m,u16(m))
        return s
    return '.word %04x'%w
def dis(a,n):
    for x in range(a,a+n,2):print('%08x %04x %s'%(x,u16(x),text(x)))
def func(a,maxn=0x3000):
    # up to rts + delay slot, not crossed by a forward branch
    far=a;x=a
    while x<a+maxn:
        w=u16(x)
        if w>>8 in(0x89,0x8b,0x8d,0x8f):
            t=x+4+((w&255)-(256 if w&128 else 0))*2;far=max(far,t)
        elif w>>12==0xa:
            t=x+4+((w&0xfff)-(4096 if w&0x800 else 0))*2
            if a<=t<a+maxn:far=max(far,t)
        print('%08x %04x %s'%(x,w,text(x)))
        if (w==0x000b or w>>12==0xa or w&0xf0ff==0x402b) and x+2>=far:
            print('%08x %04x %s'%(x+2,u16(x+2),text(x+2)));break
        x+=2
def refs(v):
    p=struct.pack('<I',v);o=D.find(p);r=[]
    while o>=0:
        if o%4==0:r.append(o+B)
        o=D.find(p,o+1)
    return r
def litusers(l):
    return [a for a in range((l-1024)&~1,l,2) if a>=B and lit(a)==l]
def region(a,n):
    # linear listing with literal pools hidden
    pool=set();x=a
    while x<a+n:
        if x in pool:x+=2;continue
        w=u16(x);l=lit(x)
        if l:pool|={l,l+2}
        if w>>12==9:pool.add(x+4+(w&255)*2)
        t=text(x)
        if t!='.word %04x'%w: print('%x %s'%(x&0xffffff,t.replace('0x8c','')))
        else: print('%x .%04x'%(x&0xffffff,w))
        x+=2
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    c=sys.argv[1];a=int(sys.argv[2],16)
    if a<B:a+=B
    if c=='dis':dis(a,int(sys.argv[3],16))
    if c=='func':func(a)
    if c=='r':region(a,int(sys.argv[3],16))
    if c=='refs':
        for r in refs(a):print('%x users %s'%(r,['%x'%u for u in litusers(r)]))

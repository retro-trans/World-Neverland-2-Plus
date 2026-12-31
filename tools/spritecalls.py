"""Where the program draws each sprite with constant arguments: spritecalls.py [FIRST LAST]
Prints call address, sprite number and x,y (r5,r6) where a constant can be followed."""
import sys;sys.path.insert(0,'tools')
from sh4 import *
import struct
O=open('work/source/disc/PLUTODC/SPOPTION.BIN','rb').read()
TEXT_END=0x8c11e000
def s8(v):return v-256 if v&128 else v
def scan(funcs):
    R={};out=[]
    def step(x):
        w=u16(x);n=w>>8&15;m=w>>4&15;t=w>>12
        if t==0xe:R[n]=s8(w&255)
        elif t==0xd:R[n]=u32(lit(x)) if lit(x)-B+4<=len(D) else None
        elif t==9:
            v=u16(x+4+(w&255)*2);R[n]=v-65536 if v&0x8000 else v
        elif t==7:R[n]=R[n]+s8(w&255) if R.get(n) is not None else None
        elif t==6 and w&15==3:R[n]=R.get(m)
        elif t==6 and w&15==2 and R.get(m) and 0x8c155500<=R[m]<0x8c155530:R[n]=u32(R[m])   # sprite group base
        elif t==6:R[n]=None
        elif t==3 and w&15==12:R[n]=(R[n]+R[m]) if None not in(R.get(n),R.get(m)) else None
        elif t in(3,) and w&15 in(8,10,14,15):R[n]=None
        elif t==5:R[n]=None
        elif t==0 and w&15 in(12,13,14):R[n]=None
        elif t==0 and w&0xff in(0x1a,0x0a,0x2a,0x29):R[n]=None
        elif t==4 and w&0xff in(0,8,0x18,0x28,1,9,0x19,0x29,5,4,0x20,0x21):R[n]=None
        elif t==2 and w&15 in(9,10,11):R[n]=None
        elif w>>8 in(0x84,0x85,0xc4,0xc5,0xc6,0xc7,0xc9,0xcb):R[0]=None
    x=B
    while x<TEXT_END:
        w=u16(x)
        if w&0xf0ff==0x400b:
            f=R.get(w>>8&15);step(x+2)
            if f in funcs:out.append((x,f,R.get(4),R.get(5),R.get(6)))
            for k in range(8):R.pop(k,None)
            x+=4;continue
        if w==0x000b:R={}
        step(x);x+=2
    return out
if __name__=='__main__':
    a,b=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,9999)
    for x,f,r4,r5,r6 in scan({0x8c12c91c}):
        if r4 is None or r4<0 or r4>=len(O)//6:
            if a==0:print('%x  id ?  x %s y %s'%(x,r5,r6))
            continue
        i=struct.unpack_from('<H',O,r4*6)[0];dx,dy=struct.unpack_from('bb',O,r4*6+4)
        if a<=i<=b:print('%x  %d  x %s y %s  (offset %d,%d)'%(x,i,r5,r6,dx,dy))

"""Draw calls of a code range in order (sprites with their label number, strings and fixed positions):
ctx.py START END  - to see which labels, numbers and strings share a line on screen"""
import sys;sys.path.insert(0,'tools')
from sh4 import *
import spritecalls as sc
F={0x8c12c91c:'SPR',0x8c114548:'STR?',0x8c014548:'STR'}
import re
a,b=int(sys.argv[1],16),int(sys.argv[2],16)
calls={x:(f,r4,r5,r6) for x,f,r4,r5,r6 in sc.scan({u32(l) for l in range(a&~3,b,4) if l-B+4<=len(D) and B<=u32(l)<0x8c12f000 and u32(l)%2==0})}
x=a
while x<b:
    if x in calls:
        f,r4,r5,r6=calls[x];n='SPR' if f==0x8c12c91c else '%06x'%(f&0xffffff)
        t=''
        if n=='SPR' and r4 is not None:t='sprite %d'%(r4+1)
        elif r4 is not None:t='r4=%x'%(r4&0xffffffff)
        print('%06x %s %s r5=%s r6=%s'%(x&0xffffff,n,t,r5,r6))
    elif lit(x) and lit(x)-B+4<=len(D):
        s=text(x)
        if '"' in s and u32(lit(x))>=0x8c120000:print('      ',s.split('<-')[1][:70])
    x+=2

"""Playtest helper: go to a place on a day of the year and press through whatever happens there.
event.py SESSION DAY MAP TILE_X TILE_Y [HOUR [SECONDS]]    needs save state 1 in the session; prints the pictures worth looking at
Time runs at the game's own pace, so the residents can walk there.  The clock is world+24 (420 per hour, 24 hours), the day of the year is the byte world+19 (0 = Day 1)."""
import sys,os,time,re,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dbg,dc
import numpy as np
from PIL import Image
W=0x8c3629c8;REC=0xaf0;SZ=0x1cc
Q='; '.join('r32 0x%x 2; r32 0x%x 1'%(dbg.BOXES+i*dbg.BOXSIZE,dbg.BOXES+i*dbg.BOXSIZE+0x40c) for i in range(3))+'; r32 0x%x 1'%(W+24)
def state(r):
    """(is a message box on screen, clock) from the reply to Q"""
    v=[[int(x,16) for x in l.split('ok ')[1].split()] for l in r.replace('\r','').split('\n') if l.startswith('r32')]
    return any(p&0xffff and p>>16 and q&0xffff!=0xffff and f>>16&255 for (p,q),(f,) in zip(v[0:6:2],v[1:6:2])),v[6][0]
def main(name,day,m,x,y,hour=5.0,secs=50):
    t0=time.time();g=dbg.Game(name);g.cmd('clear; load 1; adv 12')
    w=g.r32(W+16)[0];g.cmd('w32 0x%x 0x%x; w32 0x%x %d'%(W+16,w&0xffffff|(day-1)<<24,W+24,int(hour*420)))
    me=g.r32(W+20)[0]>>8&255;g.call(0x8c027138,W+REC+me*SZ,m,x,y);g.cmd('adv 60')
    keep=[];out=[];clock=0;idle=0
    while time.time()-t0<secs:
        r=g.cmd('adv %d; shot; %s'%(24 if idle<3 else 90,Q));box,clock=state(r);n=re.search(r'shot (\d+)\.png',r).group(1)
        q=np.asarray(Image.open(os.path.join(dc.HOME,name,n+'.png')).convert('RGB').resize((160,120))).astype(int)[16:112]
        if not any((abs(q-k)>50).mean()<.012 for k in keep):keep.append(q);out.append(n)
        if box:g.cmd('press A 4');idle=0
        else:
            idle+=1
    print('day',day,'map',m,'clock',clock,'shots',' '.join(out))
if __name__=='__main__':
    a=sys.argv;main(a[1],*map(int,a[2:6]),*[float(v) for v in a[6:8]])

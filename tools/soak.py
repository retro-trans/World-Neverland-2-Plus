"""Unattended soak test: soak.py SESSION SECONDS SEED [LIFE]
Hops between places, presses through whatever opens, keeps one picture of every different text and reports a stuck game.
soak.py SESSION SECONDS SEED LIFE STEP DAY starts on that day (30 = the last of the year), and stays in one place.
LIFE is the number of days the player has left (resident+46); 1 brings the illness and the ending."""
import sys,os,time,re,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dbg,dc,event
import numpy as np
from PIL import Image
W=event.W
def main(name,secs,seed,life=0,step=40,day=0):
    rnd=random.Random(seed);g=dbg.Game(name);t=time.time();keep=[];out=[];same=0;last=None;hop=t;stuck=0
    g.cmd('clear; load 1; adv 20');me=W+event.REC+(g.r32(W+20)[0]>>8&255)*event.SZ
    if life:a=me+44;g.cmd('w32 0x%x 0x%x'%(a,g.r32(a)[0]&0xffff|life<<16))
    if day:w=g.r32(W+16)[0];g.cmd('w32 0x%x 0x%x; w32 0x%x 9700'%(W+16,w&0xffffff|(day-1)<<24,W+24))
    while time.time()-t<secs:
        r=g.cmd('adv %d; shot; %s; press A 4'%(step,event.Q));n=re.search(r'shot (\d+)\.png',r).group(1);p=os.path.join(dc.HOME,name,n+'.png')
        im=np.asarray(Image.open(p).convert('RGB').resize((320,240))).astype(int);box,clock=event.state(r)
        light=((im[...,0]>235)&(im[...,1]>225)&(im[...,2]>180)&(im[...,2]<225)).mean();q=im.sum(2)<450
        new=light>.04 and not any((q!=k).mean()<.015 for k in keep)
        same=same+1 if last is not None and (last==im).all() else 0;last=im
        if new:keep.append(q);out.append(n)
        else:os.remove(p)
        if same==25:g.cmd('press B 4; adv 20; press START 4; adv 20; press B 4')
        if same==60:stuck=n;print('STUCK at',n,'clock',clock,flush=True);break
        if not day and not box and light<.04 and time.time()-hop>4:
            hop=time.time();g.call(0x8c027138,me,rnd.choice((0,1,2,4,7,11,12,13,15,18,24,27,28,29,33,34,35,36,37,38,40,41,43,44,45,46,47,48,49)),rnd.randint(6,12),rnd.randint(6,12))
    w=g.r32(W+16,3);print('year/day word %x'%w[0],'day',(w[0]>>24)+1,'clock',w[2],'pictures',len(out),'shots',' '.join(out))
if __name__=='__main__':main(sys.argv[1],float(sys.argv[2]),*map(int,sys.argv[3:]))

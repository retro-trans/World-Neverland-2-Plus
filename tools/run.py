"""Playtest helper: travel on foot like a player, through the real map exits (a jump with walk.py warp keeps the old scenery until the next exit).
run.py SESSION STEP...     STEP = R L U D (run that way until the map changes) | r90 l30 u8 d8 (run/walk N frames) | gX,Y (walk to a pixel) | A B X Y S (button) | wN (wait) | eN (N seconds: watch; picture and A for every message box) | shot | dc.py command in quotes"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import walk
D=dict(R='RIGHT',L='LEFT',U='UP',D='DOWN');SIDE=dict(R='UD',L='UD',U='LR',D='LR')
def leave(w,d):
    w.world();m=w.rec(w.me)[walk.MAP];last=None;k=0;n=0
    w.c('hold R')
    try:
        for _ in range(60):
            w.c('press %s 24'%D[d]);w.world()
            if w.rec(w.me)[walk.MAP]!=m:break
            p=w.pos(w.me)
            if p==last:                     # blocked: sidestep, widening to both sides
                k+=1;s=SIDE[d][(k//2)%2];w.c('press %s %d'%(D[s],14+8*k))
                if k>9:return None
            last=p
        else:return None
    finally:w.c('release R')
    w.c('adv 70');w.world();return w.rec(w.me)[walk.MAP]
if __name__=='__main__':
    n=sys.argv[1];w=walk.Walk(n)
    for a in sys.argv[2:]:
        if a in D:
            m=leave(w,a);print(a,'-> map',m,w.pos(w.me))
            if m is None:print('stuck',w.c('shot').strip());break
        elif a[0] in 'rlud' and a[1:].isdigit():w.c('press R+%s %s; adv 6'%(D[a[0].upper()],a[1:]))
        elif a[0]=='g':print('at',w.to(*map(int,a[1:].split(','))),w.pos(w.me))
        elif a in('A','B','X','Y'):w.c('press %s 5; adv 60'%a)
        elif a=='S':w.c('press START 5; adv 60')
        elif a[0]=='w' and a[1:].isdigit():w.c('adv '+a[1:])
        elif a[0]=='e' and a[1:].isdigit():
            t=time.time()
            while time.time()-t<int(a[1:]):
                w.c('adv 45')
                if w.boxes():print(w.c('adv 90; shot; press A 5; adv 20').strip())
        else:print(w.c(a).strip())

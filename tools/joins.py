"""List, in code order, every known-constant string passed to a call.  joins.py START END [callee-substring]
Built on work/source/xref.pickle (tools/xref.py).  Offsets are file offsets of 1ST_READ.BIN."""
import sys,pickle
D=open('work/source/disc/1ST_READ.BIN','rb').read();B=0x8c010000
FN={0x8c013264:'CPY',0x8c0130ec:'CAT',0x8c0130b0:'FMT',0x8c112a44:'cpyend',0x8c10fddc:'EXPAND',0x8c0141a0:'APPEND',0x8c014548:'DRAW',0x8c013db0:'DIALOG',0x8c013bfc:'BOX',0x8c014038:'MSG',0x8c013120:'LEN'}
def st(v):
    if not isinstance(v,int) or not 0x8c11e000<=v<0x8c1e0000:return None
    b=D[v-B:D.index(b'\0',v-B)]
    try:t=b.decode('cp932')
    except:return None
    return '%06x %s'%(v-B,t) if t and all(ord(c)>31 for c in t) and (len(t)>1 or not t.isascii()) else None
def rows(a,b):
    calls,_=pickle.load(open('work/source/xref.pickle','rb'));r=[]
    for t,l in calls.items():
        n=FN.get(t) or ('%x'%(t-B) if isinstance(t,int) else str(t))
        for s,regs,stk in l:
            if a<=s-B<b:
                g=['r%d='%(4+i)+st(v) for i,v in enumerate(regs) if st(v)]+['[%d]='%k+st(v) for k,v in sorted(stk.items()) if st(v)]
                r.append((s-B,n,g))
    return sorted(r,key=lambda x:x[0])
if __name__=='__main__':
    prev=0
    for s,n,g in rows(int(sys.argv[1],16),int(sys.argv[2],16)):
        if g or n in('CAT','CPY','EXPAND','APPEND','FMT','DIALOG'):
            if s-prev>0x60:print()
            print('%06x %-7s %s'%(s,n,' | '.join(g)));prev=s
